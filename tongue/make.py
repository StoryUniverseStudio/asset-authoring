"""Builds the Tongue: its mesh, and the node group that lifts it, puts it out and carries it with the jaw."""
import bpy
from human import mouth
from human.files import offer

NAME = 'Tongue'
tongue = lambda: mouth.mouth_part('Tongue', [('Tongue up', 'Float', 0., 0, 1, 'FACTOR', 'Lifts the tip to the roof of the mouth, as for l, t, d and n'), ('Tongue out', 'Float', 0., 0, 1, 'FACTOR', 'Puts the tip between the teeth, as for th. Open the jaw a little too'), ('Age', 'Float', 30., 0, 100, None, 'In years. A child has a slightly smaller tongue. Above 18 it changes nothing')])


def build(): offer('A tongue', tongue(), bpy.data.objects.new(NAME, mouth.stored('tongue', *mouth.rest())))
