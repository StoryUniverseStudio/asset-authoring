"""Builds the Teeth node group, the 32 adult teeth with their gums, and the 20 milk teeth."""
import bpy
from human import mouth
from human.files import offer

NAME, FILES = '', ('Teeth', 'Milk teeth')
teeth = lambda: mouth.mouth_part('Teeth', [('Crooked', 'Float', .5, 0, 3, 'FACTOR', 'Small shifts of each tooth'), ('Age', 'Float', 30., 0, 100, None, 'In years. Teeth come in and fall out at the usual ages. Above 18 it changes nothing')])


def build(which):
    milk = which == 'Milk teeth'; o = bpy.data.objects.new(which, mouth.stored('teeth', *mouth.rest(), milk))
    if milk: offer('The twenty milk teeth. Give them the Teeth node group', o)
    else: offer('Two rows of teeth with gums', teeth(), o)
