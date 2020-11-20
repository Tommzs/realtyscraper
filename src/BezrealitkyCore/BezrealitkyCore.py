# -*- coding: utf-8 -*-
import json
import os
import argparse
import urllib.request, urllib.error, urllib.parse
import requests
from bs4 import BeautifulSoup

BEZREALITKY = 0
SREALITY = 1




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
   'floor_from' : None,
   'floor_to' : None,
   'ownership' : [],
   'construction' : [],
   'equipped' : [],
   'miscellaneous' : [],
   'building_condition' : []
}

#List of allowed entries for selected options of the configuration
allowedConfValues = {
   'ad_type' : ['prodej', 'pronajem', 'spolubydleni', 'drazba'],
   'property_type' : ['byt', 'dum', 'pozemek', 'garaz', 'kancelar', 'nebytovy-prostor', 'chata-chalupa', 'komercni', 'ostatni'],
   'country' : ['ceska-republika', 'slovensko', None],
   'region': ['jihocesky', 'jihomoravsky', 'karlovarsky', 'kralovehradecky', 'liberecky', 'moravskoslezsky', 'olomoucky', 'pardubicky', 'plzensky', 'praha', 'stredocesky', 'ustecky', 'vysocina', 'zlinsky'],
   'dispositions' : ['garsoniera', '1-kk', '1-1', '2-kk', '2-1', '3-kk', '3-1', '4-kk', '4-1', '5-kk', '5-1', '6-kk', '6-1', '7-kk', '7-1', 'ostatni'],
   'ownership' : ['osobni', 'druzstevni', 'obecni', 'ostatni'],
   'construction' : ['cihla', 'panel', 'nizkoenergeticky', 'drevostavba', 'ostatni'],
   'equipped' : ['nevybaveny', 'castecne', 'vybaveny'],
   'miscellaneous' : ['balkon', 'terasa', 'novostavba', 'garaz', 'vytah', 'sklep', 'lodzie', 'parkovani', 'bezbarierove'],
   'building_condition': ['velmi-dobry', 'dobry', 'spatny', 've-vystavbe', 'developerske-projekty', 'novostavba', 'k-demolici', 'pred-rekonstrukci', 'po-rekonstrukci']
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







sreality_url_params = {
    'ad_type' : 'category_type_cb',
    'property_type' : 'category_main_cb',
    'dispositions' : 'category_sub_cb',
    'country' : 'locality_country_id',
    'region' : 'locality_region_id',
    'district' : 'locality_district_id',
    'building_condition' : 'building_condition',
    'miscellaneous1' : 'something_more1',
    'miscellaneous2' : 'something_more2',
    'miscellaneous3' : 'something_more3',
    'construction' : 'building_type_search',
    'ownership' : 'ownership',
    'floor' : 'floor_number',
    'area' : 'usable_area',
    'price' : 'czk_price_summary_order2'
}

sreality_adtype_translate = {
    'prodej': 1,
    'pronajem': 2,
    'drazba': 3
}

# projekty vynechany
sreality_property_type_translate = {
    'byt': 1,
    'dum': 2,
    'pozemek': 3,
    'komercni': 4,
    'ostatni': 5
}

sreality_country_translate = {
    'ceska-republika': 112,
    'slovensko': 703
}

sreality_region_translate = {
    'jihocesky': 1,
    'jihomoravsky': 14,
    'karlovarsky': 3,
    'kralovehradecky': 6,
    'liberecky': 5,
    'moravskoslezsky': 12,
    'olomoucky': 8,
    'pardubicky': 7,
    'plzensky': 2,
    'praha': 10,
    'stredocesky': 11,
    'ustecky': 4,
    'vysocina': 13,
    'zlinsky': 9
}

sreality_dispositions_translate = {
    '1+kk': 2,
    '1+1': 3,
    '2+kk': 4,
    '2+1': 5,
    '3+kk': 6,
    '3+1': 7,
    '4+kk': 8,
    '4+1': 9,
    '5+kk': 10,
    '5+1': 11,
    '6+': 12,
    'ostatni': 16  # atypicke
}

sreality_ownership_translate = {
    'osobni': 1,
    'druzstevni': 2,
    'obecni': 3
}

sreality_construction_translate = {
    'panel': 1,
    'cihla': 2,
    'ostatni': 3
}

sreality_building_condition_translate = {
    'velmi-dobry': 1,
    'dobry': 2,
    'spatny': 3,
    've-vystavbe': 4,
    'developerske-projekty': 5,
    'novostavba': 6,
    'k-demolici': 7,
    'pred-rekonstrukci': 8,
    'po-rekonstrukci': 9
}

sreality_miscellaneous_translate = {
    'balkon': 'balcony',
    'terasa': 'terrace',
    'garaz': 'garage',
    'vytah': 'elevator',
    'sklep': 'cellar',
    'lodzie': 'loggia',
    'parkovani': 'parking_lots',
    'bezbarierove': 'easy_access'
}

sreality_special_attributes_translate = {
    'balcony': 3090,
    'terrace': 3110,
    'loggia': 3100,
    'cellar': 3120,
    'parking_lots': 3140,
    'garage': 3150,
    'elevator': 3310,
    'easy_access': 1820
}

sreality_special_attributes_division = {
    0: [sreality_special_attributes_translate[x] for x in ['balcony', 'terrace', 'loggia', 'cellar']],
    1: [sreality_special_attributes_translate[x] for x in ['parking_lots', 'garage']],
    2: [sreality_special_attributes_translate[x] for x in ['elevator', 'easy_access']]
}

sreality_multipleChoice_options = ['dispositions', 'region', 'building_condition', 'construction', 'ownership']
sreality_interval_options = { 
    'floor': ['floor_from', 'floor_to'],
    'area' : ['area_from', 'area_to'],
    'price' : ['price_from', 'price_to']
}

sreality_interval_options_bounds = {
    'floor_from' : 0,
    'floor_to' : 100,
    'area_from' : 0,
    'area_to' : 10000000000,
    'price_from' : 0,
    'price_to': 10000000000
}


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
        
        elif key in ['region', 'district', 'dispositions', 'ownership', 'construction', 'equipped', 'miscellaneous', 'building_condition']:
            if not isinstance(config[elem], list):
                print('Configuration file error: wrong type of value at \'{0}\'. Must be a list.'.format(elem))
                return False
            for s in config[elem]:
                if not isinstance(s, str):
                    print('Configuration file error: wrong type of value at \'{0}\' inside the list. Must be a string.'.format(elem))
                    return False
            modConfig[key] = [s.lower() for s in config[elem]]

        elif key in ['price_from', 'price_to', 'floor_from', 'floor_to', 'area_from', 'area_to']:
            if not isinstance(config[elem], int) and config[elem] is not None:
                print('Configuration file error: wrong type of value at \'{0}\'. Must be an integer.'.format(elem))
                return False
            else:
                modConfig[key] = config[elem]
        else:
            print('Configuration file error: unknown option \'{0}\''.format(elem))
            return False

    #Check of configuration values, copy to global configuration
    for confElem in configuration:
        if confElem in modConfig:
            if confElem == 'ad_type':
                if modConfig[confElem] not in allowedConfValues[confElem]:
                    print( 'Configuration file error: wrong value at \'{0}\'. Allowed entries are: {1}'.format(confElem, allowedConfValues[confElem]))
                    return False
                elif realityCore == BEZREALITKY:
                    if modConfig[confElem] == 'drazba':
                        print( 'Configuration file error: wrong value at \'{0}\' - \'{1}\'. Entry not valid for BezrealitkyCore.'.format(confElem, modConfig[confElem]))
                        return False
                    else:
                        configuration[confElem] = modConfig[confElem]
                elif realityCore == SREALITY:
                    if modConfig[confElem] == 'spolubydleni':
                        print( 'Configuration file error: wrong value at \'{0}\' - \'{1}\'. Entry not valid for SrealityCore.'.format(confElem, modConfig[confElem]))
                        return False
                    else:
                        configuration[confElem] = sreality_adtype_translate[modConfig[confElem]]
                    
            elif confElem == 'property_type':
                if modConfig[confElem] not in allowedConfValues[confElem]:
                    print( 'Configuration file error: wrong value at \'{0}\'. Allowed entries are: {1}'.format(confElem, allowedConfValues[confElem]))
                    return False
                elif realityCore == BEZREALITKY:
                    if modConfig[confElem] in ['komercni', 'ostatni']:
                        print( 'Configuration file error: wrong value at \'{0}\' - \'{1}\'. Entry not valid for BezrealitkyCore.'.format(confElem, modConfig[confElem]))
                        return False
                    else:
                        configuration[confElem] = modConfig[confElem]
                elif realityCore == SREALITY:
                    if modConfig[confElem] == 'kancelar':
                        configuration[confElem] = sreality_property_type_translate['komercni']
                    elif modConfig[confElem] in ['garaz', 'nebytovy-prostor', 'chata-chalupa']:
                        configuration[confElem] = sreality_property_type_translate['ostatni']
                    else:
                        configuration[confElem] = sreality_property_type_translate[modConfig[confElem]]
            
            elif confElem == 'country':
                if modConfig['country'] not in allowedConfValues['country']:
                    print('Configuration file error: wrong value at \'{0}\'. Allowed entries are: {1}'.format('country', allowedConfValues['country']))
                    return False
                elif realityCore == BEZREALITKY:
                    if modConfig['country'] == 'slovensko':
                        configuration['country'] = 'slovensko'
                    else:
                        configuration['country'] = None
                elif realityCore == SREALITY:
                    if modConfig['country'] is None:
                        configuration['country'] = sreality_country_translate['ceska-republika']
                    else:
                        configuration['country'] = sreality_country_translate[modConfig['country']]

            elif confElem == 'region':
                for r in modConfig[confElem]:
                    if r not in allowedConfValues['region']:
                        print('Configuration file error: wrong value at \'{0}\'. Allowed entries are: {1}'.format(confElem, allowedConfValues[confElem]))
                        return False
                if realityCore == BEZREALITKY and modConfig['region']:
                    r = modConfig['region'][0]
                    if r == 'praha':
                        configuration['region'] = 'praha'
                    elif r == 'vysocina':
                        configuration['region'] = 'kraj-vysocina'
                    else:
                        configuration['region'] = r + '-kraj'
                elif realityCore == SREALITY:
                    configuration['region'] = [sreality_region_translate[r] for r in modConfig['region']]

            elif confElem == 'district':
                if realityCore == BEZREALITKY and modConfig[confElem]:
                    configuration[confElem] = modConfig[confElem][0]
                elif realityCore == SREALITY:
                    configuration[confElem] = []

            elif confElem == 'dispositions':
                for disp in modConfig[confElem]:
                    if disp not in allowedConfValues[confElem]:
                        print('Configuration file error: wrong value at \'{0}\'. Allowed entries are: {1}'.format(confElem, allowedConfValues[confElem]))
                        return False
                if realityCore == BEZREALITKY:
                    configuration[confElem] = modConfig[confElem]
                elif realityCore == SREALITY:
                    tempDispositions = modConfig[confElem]
                    if 'garsoniera' in tempDispositions:
                        tempDispositions.remove('garsoniera')
                        if 'ostatni' not in tempDispositions:
                            tempDispositions.append('ostatni')
                    sixplus = False
                    for disp in ['6-kk', '6-1', '7-kk', '7-1']:
                        if disp in tempDispositions:
                            sixplus = True
                            tempDispositions.remove(disp)
                    if sixplus:
                        tempDispositions.append('6+')
                    configuration['dispositions'] = [
                        sreality_dispositions_translate[disp] for disp in modConfig['dispositions']]

            elif confElem == 'ownership':
                for opt in modConfig[confElem]:
                    if opt not in allowedConfValues[confElem]:
                        print('Configuration file error: wrong value at \'{0}\'. Allowed entries are: {1}'.format(confElem, allowedConfValues[confElem]))
                        return False
                if realityCore == BEZREALITKY:
                    configuration[confElem] = modConfig[confElem]
                elif realityCore == SREALITY:
                    if modConfig[confElem] == 'ostatni':
                        print( 'Configuration file error: wrong value at \'{0}\' - \'{1}\'. Entry not valid for SrealityCore.'.format(confElem, modConfig[confElem]))
                        return False
                    else:
                        configuration['ownership'] = [sreality_ownership_translate[opt] for opt in modConfig['ownership']]

            elif confElem == 'construction':
                for opt in modConfig[confElem]:
                    if opt not in allowedConfValues[confElem]:
                        print('Configuration file error: wrong value at \'{0}\'. Allowed entries are: {1}'.format(confElem, allowedConfValues[confElem]))
                        return False
                if realityCore == BEZREALITKY:
                    configuration[confElem] = modConfig[confElem]
                elif realityCore == SREALITY:
                    tempConstruction = modConfig[confElem]
                    others = False
                    for opt in ['nizkoenergeticky', 'drevostavba']:
                        if opt in tempConstruction:
                            others = True
                            tempConstruction.remove(opt)
                    if others:
                        tempConstruction.append('ostatni')
                    configuration['construction'] = [
                        sreality_dispositions_translate[opt] for opt in modConfig['construction']]

            elif confElem in ['equipped', 'building_condition']:
                for opt in modConfig[confElem]:
                    if opt not in allowedConfValues[confElem]:
                        print('Configuration file error: wrong value at \'{0}\'. Allowed entries are: {1}'.format(confElem, allowedConfValues[confElem]))
                        return False
                if realityCore == BEZREALITKY:
                    configuration[confElem] = modConfig[confElem]
                elif realityCore == SREALITY and confElem == 'building_condition':
                    configuration['building_condition'] = [sreality_building_condition_translate[opt] for opt in modConfig['building_condition']]

            elif confElem == 'miscellaneous':
                for opt in modConfig[confElem]:
                    if opt not in allowedConfValues[confElem]:
                        print('Configuration file error: wrong value at \'{0}\'. Allowed entries are: {1}'.format(confElem, allowedConfValues[confElem]))
                        return False
                if realityCore == BEZREALITKY:
                    if 'bezbarierove' in modConfig[confElem]:
                        configuration[confElem] = modConfig[confElem].remove('bezbarierove')
                    else:
                        configuration[confElem] = modConfig[confElem]
                elif realityCore == SREALITY:
                    if 'novostavba' in modConfig[confElem]:
                        modConfig[confElem].remove('novostavba')
                        if 'novostavba' not in configuration['building_condition']:
                            configuration['building_condition'].append(sreality_building_condition_translate['novostavba'])
                    configuration['miscellaneous'] = [sreality_special_attributes_translate[sreality_miscellaneous_translate[opt]] for opt in modConfig['miscellaneous']]

            elif confElem in ['price_from', 'price_to', 'area_from', 'area_to']:
                if modConfig[confElem] is not None and modConfig[confElem] <= 0:
                    print('Configuration file error: wrong value at \'{0}\'. Must be a positive integer value'.format(confElem))
                    return False
                configuration[confElem] = modConfig[confElem]

            elif confElem in ['floor_from', 'floor_to']:
                if realityCore == SREALITY:
                    if modConfig[confElem] is not None and modConfig[confElem] <= 0:
                        print('Configuration file error: wrong value at \'{0}\'. Must be a positive integer value'.format(confElem))
                        return False
                    configuration[confElem] = modConfig[confElem]

            else:
                print(confElem)
                print('Unexpected error in configuration processing.')
                return False

    for opt in [['price_from', 'price_to'], ['area_from', 'area_to'], ['floor_from', 'floor_to']]:
        if configuration[opt[0]] is not None and configuration[opt[1]] is not None:
            if configuration[opt[0]] > configuration[opt[1]]:
                print('Configuration file error: wrong value at \'{0}\' and \'{1}\'. \'{1}\' must be larger than \'{0}\''.format(opt[0], opt[1]))
                return False

    return True


def sreality_fetch_data_api(config):
    #----------------------- CONFIG VALIDITY CHECK -----------------------------
    if check_and_copy_config(config) == False:
        print('Configuration check failed.')
        return [], False
    #---------------------------------------------------------------------------

    #----------------------- REQUEST CREATION ----------------------------------
    misc1 = []
    misc2 = []
    misc3 = []

    url = "https://www.sreality.cz/api/cs/v2/estates?"
    url = url + '{0}={1}&'.format ( sreality_url_params['ad_type'], configuration['ad_type'] )
    url = url + '{0}={1}&'.format ( sreality_url_params['property_type'], configuration['property_type'] )

    if configuration['country']:
        url = url + '{0}={1}&'.format(sreality_url_params['country'], configuration['country'])

    multipleChoice_options = sreality_multipleChoice_options
    if configuration['miscellaneous']:
        multipleChoice_options.append('miscellaneous1')
        multipleChoice_options.append('miscellaneous2')
        multipleChoice_options.append('miscellaneous3')
        for x in configuration['miscellaneous']:
            if x in sreality_special_attributes_division[0]:
                misc1.append(x)
            elif x in sreality_special_attributes_division[1]:
                misc2.append(x)
            elif x in sreality_special_attributes_division[2]:
                misc3.append(x)
        configuration['miscellaneous1'] = misc1
        configuration['miscellaneous2'] = misc2
        configuration['miscellaneous3'] = misc3

    for opt in multipleChoice_options:
        if configuration[opt]:
           url = url + '{0}={1}&'.format(sreality_url_params[opt], '|'.join([str(x) for x in configuration[opt]]))

    for opt_key, opt_val in sreality_interval_options.items():
        optFrom = opt_val[0]
        optTo = opt_val[1]
        if opt_val[0] or opt_val[1]:
            if not opt_val[0]:
                optFrom = sreality_interval_options_bounds[opt_val[0]]
            if (not opt_val[1]) or opt_val[1] < opt_val[0]:
                optTo = sreality_interval_options_bounds[opt_val[1]]
            url = url + '{0}={1}|{2}&'.format(sreality_url_params[opt_key], optFrom, optTo)

    url = url + 'per_page=20&'
    #---------------------------------------------------------------------------

    #----------------------------- REQUEST -------------------------------------
    try:
        source = requests.get(url, timeout=5).text
    except requests.ConnectionError:
        print('Connection error.')
        return [], False
    except requests.HTTPError:
        print('HTTP error.')
        return [], False
    except requests.Timeout:
        print('Request timed out.')
        return [], False
    #---------------------------------------------------------------------------

    foundAds = []
    #------------------------ PARSING AD INFO ----------------------------------
    try:
        responseData = json.loads(source)
    except json.JSONDecodeError:
        print ( 'Invalid format of downloaded JSON data.' )
        return [], False
    
    for x in responseData['_embedded']['estates']:
        addr = x['locality']
        id = x['hash_id']
        price = x['price']
        info = x['name']

        for disp in sreality_dispositions_translate:
            if int(sreality_dispositions_translate[disp]) == x['seo']['category_sub_cb']:
                linkDisposition = disp
                break
        
        for ad in sreality_adtype_translate:
            if int(sreality_adtype_translate[ad]) == configuration['ad_type']:
                adType = ad
                break

        for prop in sreality_property_type_translate:
            if int(sreality_property_type_translate[prop]) == configuration['property_type']:
                propertyType = prop
                break

        link = 'https://www.sreality.cz/detail/{0}/{1}/{2}/{3}/{4}'.format(adType, propertyType, linkDisposition, x['seo']['locality'], id)

        # print (addr)
        # print (id)
        # print(price)
        # print(info)
        # print(link)
        # print('-----------------------------------------------------------------')

        foundAds.append({"Id" : id, "Price" : price, "Address" : addr, "Info" : info, "Link" : link, "Description" : None})
    #---------------------------------------------------------------------------

    return foundAds, True




def bezrealitky_fetch_data_api(config):

    #----------------------- CONFIG VALIDITY CHECK -----------------------------
    if check_and_copy_config(config) == False:
        print('Configuration check failed.')
        return [], False
    #---------------------------------------------------------------------------

    #----------------------- URL CREATION --------------------------------------
    url = "https://www.bezrealitky.cz/vypis/nabidka-{0}/{1}".format(configuration['ad_type'], configuration['property_type'])

    for loc in bezrealitky_locationOptions:
        if configuration[loc]:
           url = url + '/{0}'.format(configuration[loc])

    if configuration['dispositions']:
        url = url + '/{0}'.format(','.join(configuration['dispositions']))

    url = url + '?'

    for price in bezrealitky_priceOptions:
        if configuration[price]:
           url = url + '{0}={1}&'.format(bezrealitky_priceURLStr[price], configuration[price])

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
realityCore = None
#CLI arguments parser
def parse_arguments ():
    global configFile
    global realityCore

    parser = argparse.ArgumentParser()
    parser.add_argument ( '-f', dest = 'configfile', type = str, action = argActionFile, help = 'Path to configuration file.', metavar = 'Config file' )
    parser.add_argument ( '-r', dest = 'realitycore', type = str, action = argActionCore, help =  'Selection of reality core - bezrealitky/sreality', metavar = 'Reality Core', required = True )

    args = parser.parse_args()
    configFile = args.configfile

    if args.realitycore == 'bezrealitky':
        realityCore = BEZREALITKY
    elif args.realitycore == 'sreality':
        realityCore = SREALITY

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

#Check function for argument parser. Checks the validity of selected reality core
class argActionCore ( argparse.Action ):
    def __call__ ( self, parser, namespace, values, option_string = None ):
        coreName = values.lower()
        if coreName != 'bezrealitky' and coreName != 'sreality':
            parser.error ( 'argument ' + self.option_strings[0] + ': valid reality core name required' )
        else:
            setattr ( namespace, self.dest, coreName )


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

    if realityCore == BEZREALITKY:
        print(bezrealitky_fetch_data_api(config))
    elif realityCore == SREALITY:
        print(sreality_fetch_data_api(config))
    

    exit ( 0 )
