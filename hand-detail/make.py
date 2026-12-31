"""Builds the Hand detail node group. The shapes are in human/digits.py."""
from human.digits import detail
from human.files import offer

NAME = 'Hand detail'


def build(): offer('Nails, knuckle folds, palm lines, tendons and veins for the hands of the Human body', detail(NAME, True))
