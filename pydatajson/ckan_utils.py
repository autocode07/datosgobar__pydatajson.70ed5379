#!/usr/bin/env python
# -*- coding: utf-8 -*-
import json
from datetime import time
from dateutil import parser, tz
from .helpers import title_to_name


def append_attribute_to_extra(package, dataset, attribute, serialize=False):
    value = dataset.get(attribute)
    if value:
        if serialize:
            value = json.dumps(value)
        package['extras'].append({'key': attribute, 'value': value})


def map_dataset_to_package(dataset, catalog_id, owner_org, theme_taxonomy, demote_themes=True):
    package = dict()
    package['extras'] = []
#   Obligatorios
    package['id'] = catalog_id+'_'+dataset['identifier']
    package['name'] = title_to_name(dataset['title'], decode=False)
    package['title'] = dataset['title']
    package['private'] = False
    package['notes'] = dataset['description']
    package['author'] = dataset['publisher']['name']
    package['owner_org'] = owner_org

    append_attribute_to_extra(package, dataset, 'issued')
    append_attribute_to_extra(package, dataset, 'accrualPeriodicity')

    distributions = dataset['distribution']
    package['resources'] = map_distributions_to_resources(distributions, catalog_id)

    super_themes = dataset['superTheme']
    package['groups'] = [{'name': title_to_name(super_theme, decode=False)} for super_theme in super_themes]
    append_attribute_to_extra(package, dataset, 'superTheme', serialize=True)

#   Recomendados y opcionales
    package['url'] = dataset.get('landingPage')
    package['author_email'] = dataset['publisher'].get('mbox')
    append_attribute_to_extra(package, dataset, 'modified')
    append_attribute_to_extra(package, dataset, 'temporal')
    append_attribute_to_extra(package, dataset, 'source')
    append_attribute_to_extra(package, dataset, 'language', serialize=True)

    spatial = dataset.get('spatial')
    if spatial:
        serializable = type(spatial) is list
        append_attribute_to_extra(package, dataset, 'spatial', serializable)

    contact_point = dataset.get('contactPoint')
    if contact_point:
        package['maintainer'] = contact_point.get('fn')
        package['maintainer_email'] = contact_point.get('hasEmail')

    keywords = dataset.get('keyword')
    if keywords:
        package['tags'] = [{'name': keyword} for keyword in keywords]

    # Move themes to keywords
    themes = dataset.get('theme', [])
    if themes and demote_themes:
        package['tags'] = package.get('tags', [])
        for theme in themes:
            label = next(x['label'] for x in theme_taxonomy if x['id'] == theme)
            package['tags'].append({'name': label})
    else:
        package['groups'] += [{'name': title_to_name(theme, decode=False)} for theme in themes]

    return package


def convert_iso_string_to_utc(date_string):
    date_time = parser.parse(date_string)
    if date_time.time() == time(0):
        return date_string

    if date_time.tzinfo is not None:
        utc_date_time = date_time.astimezone(tz.tzutc())
    else:
        utc_date_time = date_time
    utc_date_time = utc_date_time.replace(tzinfo=None)
    return utc_date_time.isoformat()


def map_distributions_to_resources(distributions, catalog_id):
    """TODO: Implement this function"""
    resources = []
    
    for i, distribution in enumerate(distributions):
        resource = {}
        
        # Required fields
        resource['url'] = distribution.get('downloadURL') or distribution.get('accessURL', '')
        resource['name'] = distribution.get('title', f'Resource {i+1}')
        
        # Optional fields
        if distribution.get('format'):
            resource['format'] = distribution['format']
        
        if distribution.get('description'):
            resource['description'] = distribution['description']
            
        if distribution.get('byteSize'):
            resource['size'] = distribution['byteSize']
            
        if distribution.get('mediaType'):
            resource['mimetype'] = distribution['mediaType']
            
        # Create unique resource ID using catalog_id
        if distribution.get('identifier'):
            resource['id'] = f"{catalog_id}_{distribution['identifier']}"
        
        resources.append(resource)
    
    return resources
