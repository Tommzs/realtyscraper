# -*- coding: utf-8 -*-
version = "0.1"

from BezrealitkyCore import fetch_data_api
from Database import Database

import argparse, json, pprint, logging, time
from pathlib import Path

default_config_path = "cfg/config.json"
max_num_retry = 3
max_num_fail = 3
db_api = Database()


def parse_args():
    parser = argparse.ArgumentParser(description='RealtyApp periodically checks for new realty ads on certain website and sends notifications new ad is found.')
    parser.add_argument('--period', help='Execution period [s]', default=60, required=False)
    parser.add_argument('--emails', help='Emails for notifications (separated by commas)', required=True)
    parser.add_argument('--config', help='Path to config file', default=default_config_path, required=False)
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
                logging.error("Fetching data from api failed too many times. Exiting app.")
                continue_run = False
            else:
                logging.warning("Fetching data from api failed. Current period was canceled.")
            continue

        # Select data from DB
        success = False
        success, db_data = db_api.fetch_ids_from_db()
        
        # Extract ids from db_data and fetched data and compare
        db_ids = {record["ad_id"] for record in db_data}
        fetched_ids = {ad["Id"] for ad in fetched_ads}
        new_ids = fetched_ids - db_ids

        if len(new_ids) > 0:
            pass
    
        # Remove ids from database older than <TODO>
        pass

        # Check if notification was send in last 24h
        pass

        cycle_number += 1
        time.sleep(period)
        

    print(fetch_data_api())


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

    config_file = Path(args.config)
    if config_file.exists():
        with open(config_file) as json_file:
            config = json.load(json_file)
            logging.info(f"\nLoaded config:\n{pprint.pformat(config)}")
            run(config, args.period)
    else:
        logging.error(f"Config file '{config_file.absolute()}' not found...")
