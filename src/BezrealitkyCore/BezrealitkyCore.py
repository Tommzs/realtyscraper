# -*- coding: utf-8 -*-
import argparse
import urllib.request, urllib.error, urllib.parse
import requests
from bs4 import BeautifulSoup

#configuration:
#  'ad_type' : 'prodej', 'pronajem', 'spolubydleni'  -- default: 'prodej'
#  'property_type' : 'byt', 'dum', 'pozemek', 'garaz', 'kancelar', 'nebytovy-prostor', 'chata-chalupa' -- default: 'byt'
#  'country' : 'ceska-republika', 'slovensko' -- default: ceska-republika
#  'region' : 'praha', ... -- default: none
#  'district' : 'chodov' ... -- default: none
#  'disposition_type' : 'garsoniera', '1-kk', '1-1', '2-kk', '2-1', ... '7-kk', '7-1', 'ostatni' -- default : none, possible multiple choices
#  'price_from' : value -- default: none
#  'price_to' : value -- default: none
#  'ownership' : ['osobni', 'druzstevni', 'obecni', 'ostatni'] -- default : none, possible multiple choices
#  'construction' : ['cihla', 'panel', 'nizkoenergeticky', 'drevostavba', 'ostatni'] -- default : none, possible multiple choices
#  'equipped' : ['nevybaveny', 'castecne', 'vybaveny'] -- default : none, possible multiple choices
#  'miscellaneous' : ['balkon', 'terasa', 'novostavba', 'garaz', 'vytah', 'sklep', 'lodzie', 'parkovani'] -- default : none, possible multiple choices

#default configuration
configuration = {
   'ad_type' : 'prodej',
   'property_type' : 'byt',
   'country' : None,
   'region' : None,
   'district' : None,
   'dispositions' : [],
   'price_from' : None,
   'price_to' : None,
   'ownership' : [],
   'construction' : [],
   'equipped' : [],
   'miscellaneous' : []
}

#translation of possible entries in 'miscellaneous' configuration to strings used in URL
miscellaneousTranslate = {
  'balkon' : 'mirador',
  'terasa' : 'terrace',
  'novostavba' : 'newBuilding',
  'garaz' : 'garage',
  'vytah' : 'lift',
  'sklep' : 'cellar',
  'lodzie' : 'loggia',
  'parkovani' : 'parking'
}

#translation of 'price_from' and 'price_to' options to strings used in URL
priceURLStr = {
  'price_from' : 'priceFrom',
  'price_to' : 'priceTo'
}

#translation of extended options in configuration to strings used in URL
extendedOptionsURLStr = {
  'ownership' : 'ownership',
  'construction' : 'construction',
  'equipped' : 'equipped',
  'miscellaneous' : 'balcony'
}

locationOptions = ['country', 'region', 'district']
priceOptions = ['price_from', 'price_to']
extendedOptions = ['ownership', 'construction', 'equipped', 'miscellaneous']


def parse_args():
    parser = argparse.ArgumentParser(description='Parse Bezrealitky.')
    parser.add_argument('--location', help='This is location')
    return parser.parse_args()

def fetch_data_api(config):

    #----------------------- CONFIG VALIDITY CHECK -----------------------------

    #---------------------------------------------------------------------------

    #----------------------- URL CREATION --------------------------------------
    url = "https://www.bezrealitky.cz/vypis/nabidka-{0}/{1}".format(configuration['ad_type'], configuration['property_type'])

    for loc in locationOptions:
        if configuration[loc]:
           url = url + '/{0}'.format(configuration[loc])

    if configuration['dispositions']:
        url = url + '/{0}'.format(','.join(dispositions))

    url = url + '?'

    for price in priceOptions:
        if configuration[price]:
           url = url + '{0}={1}&'.format(priceURLStr[price], configuration[price])

    for extOpt in extendedOptions:
        if configuration[extOpt]:
           for x in enumerate(extOpt):
               url = url + '{0}[{1}]={2}&'.format(extendedOptionsURLStr[extOpt], x[0], x[1])
    #---------------------------------------------------------------------------

    #------------------------ HTTP REQUEST -------------------------------------
    source = requests.get(url).text
    soup = BeautifulSoup ( source, 'lxml' )
    products = soup.find_all("div", "mb-4")[:-2] #last 2 entries are of no interest of us (they are not adverts but something else)
    #---------------------------------------------------------------------------

    #------------------------ PARSING AD INFO ----------------------------------
    for product in products:
        info = ' '.join(product.find("p", "product__info-text").text.split())
        productBody = product.find("div", "product__body")
        name = productBody.find('strong').text
        note = productBody.find("p", "product__note").text.strip()
        price = productBody.find("strong", "product__value").text.strip()
        link = productBody.find('a').attrs.get("href")

##        print ( name )
##        print ( price )
##        print ( note )
##        print ( link )
##        print ( info )
##        print ('-----------------------------------------------------------------')
    #---------------------------------------------------------------------------


    return [{"Id" : 1, "Price" : 1000000}, {"Id" : 2, "Price" : 5500000}], True


configFile = None
#CLI arguments parser
def parse_arguments ():
    parser = argparse.ArgumentParser()
    parser.add_argument ( '-f', dest = 'configfile', type = str, action = argActionFile, help = 'Path to configuration file.', metavar = 'Config file' )

    args = parser.parse_args()
    configFile = args.configfile

    return 1


#Check function for argument parser. Checks the validity of the path to the configuration file
class argActionFile ( argparse.Action ):
	def __call__ ( self, parser, namespace, values, option_string = None ):
		if os.path.exists ( values ):
			if os.path.isfile ( values ):
				setattr ( namespace, self.dest, os.path.abspath ( values ) )
			else:
				parser.error ( 'argument ' + self.option_strings[0] + ': path to a valid configuration file required' )
		else:
			parser.error ( 'argument ' + self.option_strings[0] + ': invalid path to configuration file' )


if __name__ == "__main__":
    if parse_arguments() == 0:
      exit ( 1 )

    if configFile != None:
       try:
            with open (configFile) as json_fin:
                config = json.load(json_fin)
       except EnvironmentError:
            print ( 'Failed to open file', configFile )
            exit ( 1 )
       except json.JSONDecodeError:
            print ( 'Invalid format of JSON configuration file.' )
            exit ( 1 )

    print(fetch_data_api(config))

    exit ( 0 )