# -*- coding: utf-8 -*-
version = "0.1"

from BezrealitkyCore import fetch_data_api
from Database import Database
from NotificationService import NotificationService

import argparse, json, pprint, logging, time, calendar
from pathlib import Path
from datetime import datetime

default_config_path = "cfg/config.json"
max_num_retry = 3
max_num_fail = 3
db_api = Database()
notification_service = None


def parse_args():
    parser = argparse.ArgumentParser(description='RealtyApp periodically checks for new realty ads on certain website and sends notifications new ad is found.')
    parser.add_argument('--period', help='Execution period [s]', default=60, required=False)
    parser.add_argument('--emails', help='Emails for notifications (separated by commas)', required=False)
    parser.add_argument('--device_group', help='Group used by PushSafer to send notifications', required=False)
    parser.add_argument('--config', help='Path to config file', default=default_config_path, required=False)
    parser.add_argument('--use_email', help='Use Emails instead of PushSafer as notification service', action='store_true')
    parser.add_argument('--verbose', help='Show debug logs', action='store_true')
    parser.add_argument('--version', help='Show version', action='store_true')
    return parser.parse_args()


def run(config, period):
    logging.info("RealityApp cycle start...")
    num_total_fail = 0
    cycle_number = 1
    
    continue_run = True
    while(continue_run):
        # Fetch data from Realty server
        logging.info(f"Running cycle {cycle_number}...")
        success = False
        for try_num in range(1, max_num_retry+1):
            logging.info(f"Fetching data from api, try {try_num}")
            fetched_ads, success = fetch_data_api(config)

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
            #TODO: Send notification to the user
            if num_total_fail >= max_num_fail:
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
            #TODO: Send notification to the user
            if num_total_fail >= max_num_fail:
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
        if len(new_ads) > 0:
            for ad in new_ads:
                message = create_message(ad)
                notification_service.send_notification(message)
            db_api.push_new_ads(new_ads)
    
        # Remove ids from database older than 1 month or more (month diff > 1)
        current_month = datetime.now().month
        ids_to_remove = [ad["id"] for ad in db_data if (current_month - (ad["posting_time"].month % 12)) > 1]
        db_api.remove_ids_from_db(ids_to_remove)

        # Check if notification was send in last 24h
        # Not implemented yet

        cycle_number += 1
        time.sleep(period)
        

    print(fetch_data_api())


def create_message(ad):
    message = {
        "Message": f"{ad['Price']:,}, {ad['Address']}, {ad['Description']}",
        "Title" : ad["Info"],
        "URL" : ad["Link"],
        "URL Title" : "Odkaz na inzerat"
        }
    return message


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
            run(config, args.period)
    else:
        logging.error(f"Config file '{config_file.absolute()}' not found...")
