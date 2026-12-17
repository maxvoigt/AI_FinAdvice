from otree.api import *
import requests
from urllib.parse import urlparse, parse_qs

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
        ## Syntax: https://surveys.sago.com/survey/selfserve/1a7f/2605112?state=419e8e99-da70-447a-b860-ac18989d10d6
        playerState = extract_state(player.participant.label)
        player.participant.url_state = playerState or 'genericURL'
        player.participantID = playerState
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
def extract_state(label):
    """Return the value of ?state=... from a URL label, or the label itself if it has none."""
    if not label:
        return None
    qs = parse_qs(urlparse(label).query)
    return qs.get('state', [label])[0]