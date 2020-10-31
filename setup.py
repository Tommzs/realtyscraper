# -*- coding: utf-8 -*-

from setuptools import setup, find_packages


with open('README.md') as f:
    readme = f.read()

with open('LICENSE') as f:
    license = f.read()

setup(
    name='sample',
    version='0.1.0',
    description='Tool for informing user about newly posted ads on reality web servers instantly',
    long_description=readme,
    author='Tomas Novak, Filip Kodytek',
    author_email='tomasnovakmail@gmail.com, phil.k@seznam.cz',
    url='https://github.com/Tommzs/realityscraper',
    license=license,
    packages=find_packages(exclude=('tests', 'docs'))
)

