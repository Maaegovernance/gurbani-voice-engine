"""Gurmukhi Engine — corpus-exact Gurbani text, a Gurmukhi-first
pronunciation layer, pluggable speech backends, synchronised captions
and vertical video.

Governing principle (Copilot's Production Standard, 17 Dec 2026):

    गुरबाणी की शुद्धता तकनीकी सुविधा के लिए नहीं बदली जाएगी
    The purity of Gurbani will not be changed for technical convenience.

Two things are judged separately, always:
  * drishya  — the on-screen text. Already corpus-exact; never altered.
  * paath    — the recited sound. The engine's whole job. If no backend
               can pronounce a line as Gurmukhi requires, the engine
               renders the line WITHOUT narration rather than ship
               wrong pronunciation.
"""

__version__ = "0.1.0"
