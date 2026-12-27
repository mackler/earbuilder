"""Clickable response regions for the eight audited two-driver scenes."""
import json
from html import escape
from pathlib import Path

SIDES = json.loads((Path(__file__).parent/'scaffold/evidence/driver-red-shirt-side.json').read_text())

def scene_response(exercise, picture):
    red = SIDES.get(exercise['picture'])
    if red is None:
        return f'<img src="{picture}" alt="Exercise scene">'
    key = exercise['answer']
    if key in ('Ten v červenom.', 'Ten v modrom.'):
        labels = ['Ten v modrom.'] * 2
        labels[red] = 'Ten v červenom.'
        buttons = ''.join(f'<button type="button" aria-label="{label}" data-answer="{label}" style="position:absolute;top:0;bottom:0;left:{50*i}%;width:50%;background:transparent;border:0"></button>'
                          for i,label in enumerate(labels))
        visual = f'<div style="position:relative;width:fit-content"><img src="{picture}" alt="Two drivers in their vehicles">{buttons}</div>'
    elif key in ('Áno.', 'Nie.'):
        visual = f'<img src="{picture}" alt="Two drivers in their vehicles">' + ''.join(
            f'<button data-answer="{label}">{label}</button>' for label in ('Áno.', 'Nie.'))
    else:
        raise ValueError('Unknown response for two-driver picture')
    return (f'<div data-key="{escape(key,quote=True)}" data-question="{escape(exercise["question"],quote=True)}">'
            f'{visual}<p role="status"></p></div>')

FEEDBACK = """<script>document.addEventListener('click',event=>{
 const button=event.target.closest('button[data-answer]');if(!button)return;
 const card=button.closest('[data-key]'), choice=button.dataset.answer;
 card.querySelector('[role=status]').textContent=card.dataset.question+' '+(choice===card.dataset.key?'Correct.':'Incorrect.')+' Your answer: '+choice+' · Correct answer: '+card.dataset.key;
 for(const b of card.querySelectorAll('button'))b.disabled=true;
 button.style.outline='3px solid #375550';
});</script>"""
