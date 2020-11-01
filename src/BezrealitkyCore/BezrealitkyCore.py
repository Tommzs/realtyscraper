# -*- coding: utf-8 -*-
import argparse

def parse_args():
    parser = argparse.ArgumentParser(description='Parse Bezrealitky.')
    parser.add_argument('--location', help='This is location')
    return parser.parse_args()

def fetch_data_api(config):
    return [{"Id" : 1, "Price" : 1000000}, {"Id" : 2, "Price" : 5500000}], True


if __name__ == "__main__":
    args = parse_args()
    print(f"Location is {args.location}") 
    print(fetch_data_api({}))
