from otree.api import *
import requests
from urllib.parse import urlparse, parse_qs
import json

doc = """
Your app description
"""

class C(BaseConstants):
    NAME_IN_URL = 'language'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


class Player(BasePlayer):
    lang = models.StringField(
        choices=[('en', 'English'), ('fr', 'Français')],
        widget=widgets.RadioSelectHorizontal,
        label="Please select your language. // Veuillez sélectionner la langue de votre choix pour l'enquête.",
    )

    participantID = models.StringField()
    


# PAGES
class LanguageSelection(Page):
    form_model = 'player'
    form_fields = ['lang']

    @staticmethod
    def is_displayed(player):
        ## Syntax: 2605112?state=2633cc67-dff3-49c1-8b71-ada10dda2cb7_uuid=gardmwbgkzx6j84v_4
        playerState = extract_state_uuid(player.participant.label)
        player.participant.url_state = json.dumps(playerState)
        player.participantID = playerState['state'] or 'genericURL'
        if player.session.config.get('recruiter') == 'prolific':
            player.participant.lang = 'en'
            return False
        else:
            return True

    @staticmethod
    def before_next_page(player, timeout_happened):
        if player.session.config.get('recruiter') == 'prolific':
            player.participant.lang = 'en'
        else:
            player.participant.lang = player.lang
        

page_sequence = [LanguageSelection]


### Helper function
def extract_state_uuid(label):
    """Return {'state': ..., 'uuid': ...} from a URL label. Without ?state=..., state is the label itself; without uuid=..., uuid is None."""
    if not label:
        return {'state': None, 'uuid': None}
    # The uuid is appended with '_' instead of '&', so parse_qs would read it as part of state
    qs = parse_qs(urlparse(label.replace('_uuid=', '&uuid=')).query)
    return {'state': qs.get('state', [label])[0], 'uuid': qs.get('uuid', [None])[0]}