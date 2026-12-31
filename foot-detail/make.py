"""Builds the Foot detail node group. The shapes are in human/digits.py."""
from human.digits import detail
from human.files import offer

NAME = 'Foot detail'


def build(): offer('Nails, folds, tendons and veins for the feet of the Human body', detail(NAME, False))
