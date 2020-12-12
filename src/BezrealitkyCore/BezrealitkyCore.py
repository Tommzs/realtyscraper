# -*- coding: utf-8 -*-
import json
import os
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
#  'dispositions' : 'garsoniera', '1-kk', '1-1', '2-kk', '2-1', ... '7-kk', '7-1', 'ostatni' -- default : none, possible multiple choices
#  'price_from' : value -- default: none
#  'price_to' : value -- default: none
#  'ownership' : ['osobni', 'druzstevni', 'obecni', 'ostatni'] -- default : none, possible multiple choices
#  'construction' : ['cihla', 'panel', 'nizkoenergeticky', 'drevostavba', 'ostatni'] -- default : none, possible multiple choices
#  'equipped' : ['nevybaveny', 'castecne', 'vybaveny'] -- default : none, possible multiple choices
#  'miscellaneous' : ['balkon', 'terasa', 'novostavba', 'garaz', 'vytah', 'sklep', 'lodzie', 'parkovani', 'bezbarierove'] -- default : none, possible multiple choices
#  'building_condition': ['velmi-dobry', 'dobry', 'spatny', 've-vystavbe', 'developerske-projekty', 'novostavba', 'k-demolici', 'pred-rekonstrukci', 'po-rekonstrukci'] -- default : none, possible multiple choices

#default configuration
configuration = {
   'ad_type' : 'prodej',
   'property_type' : 'byt',
   'country' : None,
   'region' : [],
   'district' : [],
   'dispositions' : [],
   'price_from' : None,
   'price_to' : None,
   'area_from' : None,
   'area_to' : None,
   'ownership' : [],
   'construction' : [],
   'equipped' : [],
   'miscellaneous' : []
}

#List of allowed entries for selected options of the configuration
allowedConfValues = {
   'ad_type' : ['prodej', 'pronajem', 'spolubydleni'],
   'property_type' : ['byt', 'dum', 'pozemek', 'garaz', 'kancelar', 'nebytovy-prostor', 'chata-chalupa'],
   'country' : ['ceska-republika', 'slovensko', None],
   'region': ['jihocesky', 'jihomoravsky', 'karlovarsky', 'kralovehradecky', 'liberecky', 'moravskoslezsky', 'olomoucky', 'pardubicky', 'plzensky', 'praha', 'stredocesky', 'ustecky', 'vysocina', 'zlinsky'],
   'district' : ['holesovice', 'nove-mesto', 'zizkov', 'vinohrady'],
   'dispositions' : ['garsoniera', '1-kk', '1-1', '2-kk', '2-1', '3-kk', '3-1', '4-kk', '4-1', '5-kk', '5-1', '6-kk', '6-1', '7-kk', '7-1', 'ostatni'],
   'ownership' : ['osobni', 'druzstevni', 'obecni', 'ostatni'],
   'construction' : ['cihla', 'panel', 'nizkoenergeticky', 'drevostavba', 'ostatni'],
   'equipped' : ['nevybaveny', 'castecne', 'vybaveny'],
   'miscellaneous' : ['balkon', 'terasa', 'novostavba', 'garaz', 'vytah', 'sklep', 'lodzie', 'parkovani']
}

#translation of possible entries in 'district' configuration to strings used in URL
bezrealitky_districtTranslate = {
    'holesovice' : 'praha-holesovice',
    'zizkov' : 'praha-zizkov',
    'nove-mesto' : 'praha-nove-mesto',
    'vinohrady' : 'praha-vinohrady'
}

#translation of possible entries in 'miscellaneous' configuration to strings used in URL
bezrealitky_miscellaneousTranslate = {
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
bezrealitky_priceURLStr = {
  'price_from' : 'priceFrom',
  'price_to' : 'priceTo'
}

#translation of 'area_from' and 'area_to' options to strings used in URL
bezrealitky_areaURLStr = {
  'area_from' : 'surfaceFrom',
  'area_to' : 'surfaceTo'
}

#translation of extended options in configuration to strings used in URL
bezrealitky_extendedOptionsURLStr = {
  'ownership' : 'ownership',
  'construction' : 'construction',
  'equipped' : 'equipped',
  'miscellaneous' : 'balcony'
}

bezrealitky_locationOptions = ['country', 'region', 'district']
bezrealitky_priceOptions = ['price_from', 'price_to']
bezrealitky_areaOptions = ['area_from', 'area_to']
bezrealitky_extendedOptions = ['ownership', 'construction', 'equipped', 'miscellaneous']



#Checks the validity of the input configuration and performs a copy of defined values to global configuration
def check_and_copy_config ( config ):
    modConfig = {}
    #lowercase for all keys and their values of the config dictionary and type check of values
    for elem in config:
        key = elem.lower()
        if key in ['ad_type', 'property_type']:
            if not isinstance(config[elem], str):
                print('Configuration file error: wrong type of value at \'{0}\'. Must be a string.'.format(elem))
                return False
            else:
                modConfig[key] = config[elem].lower()

        elif key == 'country':
            if not isinstance(config[elem], str) and config[elem] is not None:
                print('Configuration file error: wrong type of value at \'{0}\'. Must be a string or None.'.format(elem))
                return False
            else:
                if config[elem] == None:
                    modConfig[key] = config[elem]
                else:
                    modConfig[key] = config[elem].lower()
        
        elif key in ['region', 'district', 'dispositions', 'ownership', 'construction', 'equipped', 'miscellaneous']:
            if not isinstance(config[elem], list):
                print('Configuration file error: wrong type of value at \'{0}\'. Must be a list.'.format(elem))
                return False
            for s in config[elem]:
                if not isinstance(s, str):
                    print('Configuration file error: wrong type of value at \'{0}\' inside the list. Must be a string.'.format(elem))
                    return False
            modConfig[key] = [s.lower() for s in config[elem]]

        elif key in ['price_from', 'price_to', 'area_from', 'area_to']:
            if not isinstance(config[elem], int) and config[elem] is not None:
                print('Configuration file error: wrong type of value at \'{0}\'. Must be an integer.'.format(elem))
                return False
            else:
                modConfig[key] = config[elem]
        # else:
        #     print('Configuration file error: unknown option \'{0}\''.format(elem))
        #     return False

    for elem in configuration:
        if elem not in modConfig:
            modConfig[elem] = configuration[elem]

    #Check of configuration values, copy to global configuration
    for confElem in configuration:
        if confElem in modConfig:
            if confElem in ['ad_type', 'property_type']:
                if modConfig[confElem] not in allowedConfValues[confElem]:
                    print( 'Configuration file error: wrong value at \'{0}\'. Allowed entries are: {1}'.format(confElem, allowedConfValues[confElem]))
                    return False
                else:
                    configuration[confElem] = modConfig[confElem]
            
            elif confElem == 'country':
                if modConfig['country'] not in allowedConfValues['country']:
                    print('Configuration file error: wrong value at \'{0}\'. Allowed entries are: {1}'.format('country', allowedConfValues['country']))
                    return False
                if modConfig['country'] == 'slovensko':
                    configuration['country'] = 'slovensko'
                else:
                    configuration['country'] = None

            elif confElem == 'region':
                for r in modConfig[confElem]:
                    if r not in allowedConfValues['region']:
                        print('Configuration file error: wrong value at \'{0}\'. Allowed entries are: {1}'.format(confElem, allowedConfValues[confElem]))
                        return False
                if modConfig['region']:
                    r = modConfig['region'][0]
                    if r == 'praha':
                        configuration['region'] = 'praha'
                    elif r == 'vysocina':
                        configuration['region'] = 'kraj-vysocina'
                    else:
                        configuration['region'] = r + '-kraj'

            elif confElem == 'district':
                if modConfig[confElem]:
                    if modConfig[confElem][0] not in allowedConfValues['district']:
                        print('Configuration file error: wrong value at \'{0}\'. Allowed entries are: {1}'.format(confElem, allowedConfValues[confElem]))
                        return False
                    configuration[confElem] = modConfig[confElem][0]

            elif confElem in ['dispositions', 'ownership', 'construction', 'equipped', 'miscellaneous']:
                optList = []
                for disp in modConfig[confElem]:
                    if disp in allowedConfValues[confElem]:
                        optList.append(disp)
                configuration[confElem] = optList

            elif confElem in ['price_from', 'price_to', 'area_from', 'area_to']:
                if modConfig[confElem] is not None and modConfig[confElem] <= 0:
                    print('Configuration file error: wrong value at \'{0}\'. Must be a positive integer value'.format(confElem))
                    return False
                configuration[confElem] = modConfig[confElem]

    for opt in [['price_from', 'price_to'], ['area_from', 'area_to']]:
        if configuration[opt[0]] is not None and configuration[opt[1]] is not None:
            if configuration[opt[0]] > configuration[opt[1]]:
                print('Configuration file error: wrong value at \'{0}\' and \'{1}\'. \'{1}\' must be larger than \'{0}\''.format(opt[0], opt[1]))
                return False

    return True




def fetch_data_api(config):

    #----------------------- CONFIG VALIDITY CHECK -----------------------------
    if check_and_copy_config(config) == False:
        print('Configuration check failed.')
        return [], False
    #---------------------------------------------------------------------------

    #----------------------- URL CREATION --------------------------------------
    url = "https://www.bezrealitky.cz/vypis/nabidka-{0}/{1}".format(configuration['ad_type'], configuration['property_type'])

    if configuration['district']:
        configuration['district'] = bezrealitky_districtTranslate[configuration['district']]

    for loc in bezrealitky_locationOptions:
        if configuration[loc]:
            url = url + '/{0}'.format(configuration[loc])

    if configuration['dispositions']:
        url = url + '/{0}'.format(','.join(configuration['dispositions']))

    url = url + '?'

    for price in bezrealitky_priceOptions:
        if configuration[price]:
           url = url + '{0}={1}&'.format(bezrealitky_priceURLStr[price], configuration[price])

    for area in bezrealitky_areaOptions:
        if configuration[area]:
           url = url + '{0}={1}&'.format(bezrealitky_areaURLStr[area], configuration[area])

    for extOpt in bezrealitky_extendedOptions:
        if configuration[extOpt]:
           for x in enumerate(configuration[extOpt]):
               url = url + '{0}[{1}]={2}&'.format(bezrealitky_extendedOptionsURLStr[extOpt], x[0], x[1])
    #---------------------------------------------------------------------------

    #------------------------ HTTP REQUEST -------------------------------------
    # print ( url )
    try:
        source = requests.get(url, timeout=5).text
    except requests.ConnectionError:
        print ('Connection error.')
        return [], False
    except requests.HTTPError:
        print ('HTTP error.')
        return [], False
    except requests.Timeout:
        print ('Request timed out.')
        return [], False
        
    soup = BeautifulSoup ( source, 'html.parser' )
    products = soup.find_all("div", "mb-4")[:-2] #last 2 entries are of no interest of us (they are not adverts but something else)
    #---------------------------------------------------------------------------

    foundAds = []
    #------------------------ PARSING AD INFO ----------------------------------
    for product in products:
        id = int(product.find("article").attrs.get("id").split('-')[1])
        info = ' '.join(product.find("p", "product__info-text").text.split())
        productBody = product.find("div", "product__body")
        name = productBody.find('strong').text
        note = productBody.find("p", "product__note").text.strip()
        price = productBody.find("strong", "product__value").text.strip()
        link = productBody.find('a').attrs.get("href")

        price = int(price.strip("Kč").replace(".","")) #quick and dirty, locale did not work correctly

        if 'https://www.bezrealitky.cz' not in link:
            link = 'https://www.bezrealitky.cz' + link

        foundAds.append({"Id" : id, "Price" : price, "Address" : name, "Info" : note, "Link" : link, "Description" : info})
        # print( id )
        # print ( name )
        # print ( price )
        # print ( note )
        # print ( link )
        # print ( info )
        # print ('-----------------------------------------------------------------')
    #---------------------------------------------------------------------------


    return foundAds, True


configFile = None
#CLI arguments parser
def parse_arguments ():
    global configFile

    parser = argparse.ArgumentParser()
    parser.add_argument ( '-f', dest = 'configfile', type = str, action = argActionFile, help = 'Path to configuration file.', metavar = 'Config file' )

    args = parser.parse_args()
    configFile = args.configfile

    return True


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
    if parse_arguments() == False:
        exit ( 1 )

    if configFile is not None:
        try:
            with open (configFile) as json_fin:
                config = json.load(json_fin)
        except EnvironmentError:
            print ( 'Failed to open file', configFile )
            exit ( 1 )
        except json.JSONDecodeError:
            print ( 'Invalid format of JSON configuration file.' )
            exit ( 1 )
    else:
        config = configuration
    
    print(fetch_data_api(config))
    

    exit ( 0 )
