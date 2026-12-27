"""Authored listening-task inventory. Translations and practice responses are separate from trial keys."""
def lesson(key, phrases, meaning, grammar, task, ambiguity, alternative, check, choices, correct):
    return dict(id=key,phrases=phrases,meaning=meaning,grammar=grammar,task=task,ambiguity=ambiguity,
                alternative=alternative,check=check,choices=choices,correct=correct)

ACTION=lesson('successive-states',['najprv','potom','Čo bolo najprv?'],'What happened first?',
              'Interrogative čo + past copula + time adverb','Read a before-and-after action.',
              'Two panels can also represent simultaneous alternatives.','Čo sa stalo?',
              'The arrow points right. Which picture shows the beginning?', ['Left panel','Right panel'],0)
COMPARE=lesson('simultaneous-scenes',['obrázok','Ktorý obrázok?'],'Which picture?',
               'Interrogative adjective agrees with masculine obrázok','Choose a scene matching a spatial relation.',
               'The two pictures could be mistaken for two moments.','Na ktorom obrázku?',
               'One dot is above a board and the other below it. What are you comparing?',
               ['Two positions','Two moments in time'],0)
CONFIRM=lesson('confirm',['pravda','Je to pravda?'],'Is it true?',
               'Copula + demonstrative + predicate noun','Confirm or contradict a proposition.',
               'A yes answer confirms the question even when it describes closure.','Je to tak?',
               'If the question describes the opposite of what you heard, how do you answer?', ['Áno.','Nie.'],1)
PROPERTY=lesson('property',['kabát','Je kabát červený?'],'Is the coat red?',
                'Predicate adjective agrees with masculine subject','Identify the colour of one garment.',
                'The coat changes location between panels. Its colour stays constant.','Akú farbu má kabát?',
                'The same coat is on the stand and then on the person. What should you inspect?', ['The coat’s location','The coat’s colour'],1)

# The inventory distinguishes the task from the medium. Motion requires a
# dynamic asset. The pilot demonstrates endpoint change using paired stills.
VISUAL_TASKS = frozenset({'single-object','property','spatial-relation','simultaneous-scenes',
                          'successive-states','change','motion','temporal-order','scene-selection'})
