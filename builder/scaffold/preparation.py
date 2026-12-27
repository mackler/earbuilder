"""Authored translations for each expression and its exact lexical contrast."""
MEANINGS = {
    'coat': [
        ('put on (clothing)', 'take off (clothing)'),
        ('to get dressed', 'to get undressed'),
        ('what to put on', 'what to take off'),
        ('what you should put on', 'what you should take off'),
        ('They would tell you what to put on.', 'They would tell you what to take off.'),
        ('They would keep telling you what to put on.', 'They would keep telling you what to take off.'),
        ('They would keep telling you where to go and what to put on.', 'They would keep telling you where to go and what to take off.'),
        ('They would keep telling you where you should go and what you should put on.', 'They would keep telling you where you should go and what you should take off.'),
    ],
    'layers': [
        ('under', 'above'),
        ('under the casing', 'above the casing'),
        ('under the reinforced concrete casing', 'above the reinforced concrete casing'),
        ('The dust is under the reinforced concrete casing.', 'The dust is above the reinforced concrete casing.'),
        ('Radioactive dust is located under the reinforced concrete casing.', 'Radioactive dust is located above the reinforced concrete casing.'),
        ('According to estimates, radioactive dust is located under the reinforced concrete casing.', 'According to estimates, radioactive dust is located above the reinforced concrete casing.'),
        ('According to estimates, there are tonnes of radioactive dust under the reinforced concrete casing.', 'According to estimates, there are tonnes of radioactive dust above the reinforced concrete casing.'),
        ('According to estimates, there are four tonnes of radioactive dust under the reinforced concrete casing.', 'According to estimates, there are four tonnes of radioactive dust above the reinforced concrete casing.'),
        ('According to conservative estimates, there are at least four tonnes of radioactive dust under the reinforced concrete casing.', 'According to conservative estimates, there are at least four tonnes of radioactive dust above the reinforced concrete casing.'),
    ],
    None: [
        ('they opened', 'they closed'),
        ('they opened their own factory', 'they closed their own factory'),
        ('The father and uncle opened their own factory.', 'The father and uncle closed their own factory.'),
        ('His father and his uncle opened their own factory.', 'His father and his uncle closed their own factory.'),
        ('In Munich his father and his uncle opened their own factory.', 'In Munich his father and his uncle closed their own factory.'),
        ('They moved to Munich, where his father and his uncle opened their own factory.', 'They moved to Munich, where his father and his uncle closed their own factory.'),
        ('His family moved to Munich, where his father and his uncle opened their own factory.', 'His family moved to Munich, where his father and his uncle closed their own factory.'),
        ('In 1880 his family moved to Munich, where his father and his uncle opened their own factory.', 'In 1880 his family moved to Munich, where his father and his uncle closed their own factory.'),
    ],
}

ARROW = [
    ('šípka', 'an arrow'),
    ('Ukazuje šípka', 'Does the arrow show'),
    ('tú činnosť', 'that action'),
    ('o ktorej sa hovorí', 'which is being talked about'),
    ('pri výbere oblečenia', 'when choosing clothes'),
    ('Ukazuje šípka tú činnosť, o ktorej sa hovorí pri výbere oblečenia?',
     'Does the arrow show the action being discussed when choosing clothes?'),
]

# Statements used outside the preparation staircase (short, control and transfer).
OTHER_STATEMENTS = {
    'Máš si obliecť kabát.': 'You should put on your coat.',
    'Máš si vyzliecť kabát.': 'You should take off your coat.',
    'Pozri sa na vešiak.': 'Look at the coat stand.',
    'Nemám ani poňatia, čo si mám obliecť.': 'I have no idea what to put on.',
    'Nemám ani poňatia, čo si mám vyzliecť.': 'I have no idea what to take off.',
    'Bodka je pod doskou.': 'The dot is below the board.',
    'Bodka je nad doskou.': 'The dot is above the board.',
    'Na obrázkoch vidíš dve dosky.': 'You can see two boards in the pictures.',
    'Dvakrát sa mi pod vodou omotal okolo krku a prehodil sa na chrbát.':
        'Twice he wrapped himself around my neck under water and rolled onto his back.',
    'Dvakrát sa mi nad vodou omotal okolo krku a prehodil sa na chrbát.':
        'Twice he wrapped himself around my neck above water and rolled onto his back.',
    'Muži otvorili vlastnú továreň.': 'The men opened their own factory.',
    'Muži zatvorili vlastnú továreň.': 'The men closed their own factory.',
    'Bratia pracovali spolu.': 'The brothers worked together.',
}
