# -*- coding: utf-8 -*-
version = "1.0"

from Database import Database
from NotificationService import NotificationService
import importlib

import argparse, json, pprint, logging, time, calendar
from pathlib import Path
from datetime import datetime
from random import randint

default_config_path = "cfg/config.json"
max_num_retry = 3
max_num_fail = 3
db_api = Database()
notification_service = None


def parse_args():
    parser = argparse.ArgumentParser(description='RealtyApp periodically checks for new realty ads on certain website and sends notifications new ad is found.')
    parser.add_argument('--core', help='Core to be used (eg. BezrealitkyCore', default='SrealityCore', required=True)
    parser.add_argument('--period', help='Execution period [s]', default=60, required=False)
    parser.add_argument('--emails', help='Emails for notifications (separated by commas)', required=False)
    parser.add_argument('--device_group', help='Group used by PushSafer to send notifications', required=False)
    parser.add_argument('--config', help='Path to config file', default=default_config_path, required=False)
    parser.add_argument('--use_email', help='Use Emails instead of PushSafer as notification service', action='store_true')
    parser.add_argument('--single_run', help='Single run only (to allow this script to be scheduled instead of running continuously.', action='store_true')
    parser.add_argument('--instance', help='Unique ID of instance', default=randint(0, 9223372036854775807), required=False)
    parser.add_argument('--verbose', help='Show debug logs', action='store_true')
    parser.add_argument('--version', help='Show version', action='store_true')
    return parser.parse_args()


def run(config, period, core, single_run, instance_id):

    if not db_api.create_instance_table(instance_id):
        logging.error("Table was not created sucesfully")

    logging.info("Importing Core module")
    core = importlib.import_module(core)

    logging.info("RealityApp cycle start...")
    num_total_fail = 0
    cycle_number = 1
    last_notification_send = datetime.now().timestamp()
    
    continue_run = True
    while(continue_run):
        # Fetch data from Realty server
        logging.info(f"Running cycle {cycle_number}...")
        success = False
        for try_num in range(1, max_num_retry+1):
            logging.info(f"Fetching data from api, try {try_num}")
            fetched_ads, success = core.fetch_data_api(config)

            if success:
                logging.info("Fetching data successful.")
                break
            else:
                if try_num != max_num_retry:
                    logging.warning("Fetchig data from api failed, retrying...")
                    time.sleep(min(period/10, 10))

        # Handle failure   
        if not success:
            num_total_fail += 1
            if num_total_fail >= max_num_fail:
                notification_service.send_notification("Fetching data from api/db failed too many times. Exiting app.")
                logging.error("Fetching data from api/db failed too many times. Exiting app.")
                continue_run = False
            else:
                logging.warning("Fetching data from api/db failed. Current period was canceled.")
            continue

        # Select data from DB
        success, db_data = db_api.fetch_ids_from_db()

        # Handle failure 
        if not success:
            num_total_fail += 1
            if num_total_fail >= max_num_fail:
                notification_service.send_notification("Fetching data from api/db failed too many times. Exiting app.")
                logging.error("Fetching data from api/db failed too many times. Exiting app.")
                continue_run = False
            else:
                logging.warning("Fetching data from api/db failed. Current period was canceled.")
            continue
        
        # Extract ids from db_data and fetched data and compare
        db_ids = {record["ad_id"] for record in db_data}
        fetched_ids = {ad["Id"] for ad in fetched_ads}
        new_ids = fetched_ids - db_ids

        new_ads = [ad for ad in fetched_ads if ad["Id"] in new_ids]

        # Send notification and add IDs to db
        datetime_now = datetime.now()
        if len(new_ads) > 0:
            for ad in new_ads:
                message = create_message(ad)
                if cycle_number > 1 or (single_run and len(db_data) > 0): 
                    notification_service.send_notification(message)
                    last_notification_send = datetime.now().timestamp()
                else:
                    logging.info("No notifications in first cycle to avoid spamming with notifications.")
            db_api.push_new_ads(new_ads)
    
        # Remove ids from database older than 1 month or more (month diff > 1)
        
        current_month = datetime_now.month
        ids_to_remove = [ad["id"] for ad in db_data if month_diff(current_month, ad["posting_time"].month) > 1]
        db_api.remove_ids_from_db(ids_to_remove)

        # Check if notification was send in last 24h
        if (datetime_now.timestamp() - last_notification_send) > (60*60*24):
            notification_service.send_notification("There was no new ad in 24 hours")
            last_notification_send = datetime.now().timestamp()

        cycle_number += 1

        if not single_run:
            time.sleep(period)
        

    logging.info("RealtyApp exits.")


def create_message(ad):
    message = {
        "Message": f"{ad['Price']:,}, {ad['Address']}, {ad['Description']}",
        "Title" : ad["Info"],
        "URL" : ad["Link"],
        "URL Title" : "Odkaz na inzerat"
        }
    return message


def month_diff(current, posting):
    if posting > current:
        current += 12
    return (current - posting)



if __name__ == "__main__":
    # Parse arguments
    args = parse_args()

    # Print version and exit
    if args.version:
        print(f"RealityApp v{version}")
        exit()

    # Configure log level
    if args.verbose:
        level = logging.INFO
    else:
        level = logging.WARNING
    logging.basicConfig(format='%(asctime)s %(levelname)s: %(message)s', level=level)

    if args.use_email and args.emails is None:
        raise Exception("No emails specified for NotificationService.")

    notification_service = NotificationService(use_email=args.use_email, device_group=args.device_group)

    config_file = Path(args.config)
    if config_file.exists():
        with open(config_file) as json_file:
            config = json.load(json_file)
            logging.info(f"\nLoaded config:\n{pprint.pformat(config)}")
            run(config, args.period, args.core, args.single_run, args.instance)
    else:
        logging.error(f"Config file '{config_file.absolute()}' not found...")
