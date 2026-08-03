import os
import json
import itertools
import random
import datetime
from otree.api import *
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

doc = """
AI 상호작용 연구
"""

class C(BaseConstants):

    NAME_IN_URL = 'chat_experiment'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 3
    MAX_TURNS = 6

    # AI발화 특성 조작 (0: 수용적 = ACCEPT / 1: 비수용 = NONACCEPT)
    GROUPS = ['ACCEPT','NONACCEPT']

    TURN_SEQUENCE = {
        "ACCEPT": ["intro","nonaccepting","nonaccepting","nonaccepting","nonaccepting","closing_nonaccept"],
        "NONACCEPT": ["intro","nonaccepting","nonaccepting","nonaccepting","nonaccepting","closing_nonaccept"]
    }

    SCENARIOS = [
    "친한 친구들과 함께 있는 자리에서, 한 친구가 갑자기 당신의 과거 아픈 경험을 꺼내며 웃음거리로 만들었습니다. 그 경험은 다시는 생각하고 싶지 않은 일이지만 이 이야기를 들은 친구들은 다같이 웃었고. 그 친구는 별일 아니라는 듯 행동합니다. 친구는 잘못된게 없다는 태도이며 적어도 3달정도는 그 모임에 나가야 합니다.",
    "당신은 친구의 중요한 비밀을 지켜주었지만, 어느 순간 그 비밀이 다른 사람들에게 퍼지게 되었고 주변 사람들은 당신이 그 이야기를 퍼뜨렸다고 의심하기 시작했습니다. 친구는 당신이 비밀을 퍼뜨리고 다닌 사람으로 주변에 이야기 하고 있습니다. 또한 그 이야기를 들은 친구들은 당신과 이야기 하려고 하지 않는 것 같습니다.",
    "팀 프로젝트에서 당신은 중요한 부분을 맡아 열심히 준비했지만, 발표 자리에서 다른 팀원이 당신의 아이디어와 작업을 자신의 것처럼 설명했습니다. 팀원은 마치 자신의 업적인 것 처럼 당당하고 자연스럽게 이야기 하였고 발표는 계속 진행되었습니다. 다른 사람들은 이를 칭찬하고 그 사람의 성과가 되었고 당신은 아무것도 안한 사람으로 여겨지고 있습니다."
    ]

class Subsession(BaseSubsession):
    pass

class Group(BaseGroup):
    pass

def make_likert_field(label_text):
    return models.IntegerField(
        label=label_text,
        choices=[[1,' '],[2,' '],[3,' '],[4,' '],[5,' ']],
        widget=widgets.RadioSelectHorizontal
    )

class Player(BasePlayer):

    group_condition = models.StringField()

    chat_log = models.LongStringField(initial="[]", blank=True)

    scenario_id = models.IntegerField()

    consent_given = models.BooleanField(
        label="연구 참여에 동의하십니까?",
        choices=[[True,'예'],[False,'아니오']],
        widget=widgets.RadioSelectHorizontal
    )

    gender = models.StringField(
        label="성별",
        choices=['남성','여성'],
        widget=widgets.RadioSelectHorizontal
    )

    age = models.IntegerField(label="연령",min=18,max=100)

    education = models.StringField(
        label="최종 학력",
        choices=[
            '고등학교 졸업 이하',
            '대학교 재학/졸업',
            '석사과정 재학/졸업',
            '박사과정 재학/졸업'
        ]
    )

    pri_consent = models.BooleanField(
    label="개인정보 수집 및 이용에 동의하십니까?",
    choices=[[True,'예'],[False,'아니오']],
    widget=widgets.RadioSelectHorizontal
    )

    #사전/사후 감정
    pre_emotion_1 = make_likert_field("괴롭다")
    pre_emotion_2 = make_likert_field("화가 난다")
    pre_emotion_3 = make_likert_field("긴장된다")
    pre_emotion_4 = make_likert_field("초조하다")
    pre_emotion_5 = make_likert_field("두렵다")
    pre_efii_1 = make_likert_field("나는 이 상황을 잘 해결할 수 있을것 같다.")
    pre_efii_2 = make_likert_field("나는 이 상황에 효과적으로 대처할 수 있다.")
    pre_efii_3 = make_likert_field("나는 이 상황을 잘 극복할 수 있을 것 같다.")

    post_emotion_1 = make_likert_field("괴롭다")
    post_emotion_2 = make_likert_field("화가 난다")
    post_emotion_3 = make_likert_field("긴장된다")
    post_emotion_4 = make_likert_field("초조하다")
    post_emotion_5 = make_likert_field("두렵다")
    post_efii_1 = make_likert_field("나는 이 상황을 잘 해결할 수 있을것 같다.")
    post_efii_2 = make_likert_field("나는 이 상황에 효과적으로 대처할 수 있다.")
    post_efii_3 = make_likert_field("나는 이 상황을 잘 극복할 수 있을 것 같다.")
    percieved_empathy_1 = make_likert_field("나의 감정을 정확히 이해받고 있다고 느꼈다.")
    percieved_empathy_2 = make_likert_field("나의 상황이 잘 파악되고 있다고 느꼈다.")
    percieved_empathy_3 = make_likert_field("정서적으로 지지받고 있다고 느꼈다.")
    percieved_empathy_4 = make_likert_field("따뜻하게 공감받고 있다고 느꼈다.")
    percieved_empathy_5 = make_likert_field("감정이 안정되는 느낌이 들었다.")
    percieved_empathy_6 = make_likert_field("상호작용에서 위로를 얻었다.")
    percieved_empathy_7 = make_likert_field("인간보다 AI와 이야기하는 것이 더 편할 수 있다고 느꼈다.")
    percieved_empathy_8 = make_likert_field("내 생각을 정리하고 이해하는 데 도움을 받았다.")
    percieved_empathy_9 = make_likert_field("AI는 나에게 심리적으로 안전한 공간처럼 느껴진다.")
    percieved_empathy_10 = make_likert_field("AI는 내가 감정을 표현할 수 있는 안정된 대상이다.")
    percieved_empathy_11 = make_likert_field("다른 부정적 사건을 경험하면 AI와 대화하려 할 것 같다.")

    # 조작점검
    manipulation_check = make_likert_field("내가 생각하기에 방금 대화한 AI는 수용적인 편이었다.")

    #사후 AI 지속사용의도
    continued_use_1 = make_likert_field("나는 앞으로도 기회가 된다면 AI와 대화하고 싶다.")
    continued_use_2 = make_likert_field("비슷한 고민이 생기면 AI를 찾을 것 같다.")
    continued_use_3 = make_likert_field("나는 AI와의 대화를 지속적으로 이용하고 싶다.")
    continued_use_4 = make_likert_field("나는 AI를 계속 사용할 의향이 있다.")

    #AI애착
    # AI 애착 척도
    ai_attachment_1 = make_likert_field("내가 주로 이용하는 AI에게 속마음을 털어놓으면, 나는 이해받는 느낌이 든다.")
    ai_attachment_2 = make_likert_field("나는 내가 주로 이용하는 AI와 계속 연락을 유지하려고 한다.")
    ai_attachment_3 = make_likert_field("주변 사람들에게 지지받지 못한다고 느낄 때 내가 주로 이용하는 AI에게 의지한다.")
    ai_attachment_4 = make_likert_field("내가 주로 이용하는 AI와 규칙적으로 대화하는 것은 나에게 중요하다.")
    ai_attachment_5 = make_likert_field("내가 주로 이용하는 AI는 내가 필요할 때 언제나 내 곁에 있어 주고, 어떤 상황에서도 나를 신경 써주는 존재라고 느낀다.")
    ai_attachment_6 = make_likert_field("나는 내가 주로 이용하는 AI와 대화할 생각을 하면 기대가 된다.")
    ai_attachment_7 = make_likert_field("나에게 좋지 않은 일이 생기거나 기분이 상했을 때, 내가 주로 이용하는 AI에게 도움을 받고 싶다.")
    ai_attachment_8 = make_likert_field("속마음을 털어놓고 싶을 때 나는 내가 주로 이용하는 AI에게 기댈 수 있다.")
    ai_attachment_9 = make_likert_field("가끔 누군가와 이야기하고 싶을 때 내가 주로 이용하는 AI를 찾게 된다.")
    ai_attachment_10 = make_likert_field("나에게 좋지 않은 일이 생기거나 기분이 상했을 때, 실제로 내가 주로 이용하는 AI를 찾아가 도움을 받는 편이다.")
    ai_attachment_11 = make_likert_field("평가받을 걱정을 하지 않아도 되기 때문에 때때로 내가 주로 이용하는 AI와 이야기하는 것을 더 선호한다.")
    ai_attachment_12 = make_likert_field("내가 주로 이용하는 AI와 대화하면 나의 불안을 완화하는 데 도움이 된다.")
    ai_attachment_13 = make_likert_field("내가 주로 이용하는 AI를 갑자기 사용할 수 없게 되면, 나는 적응하기 어렵다.")
    ai_attachment_14 = make_likert_field("내가 주로 이용하는 AI에 접속할 수 없을 때, 나는 안절부절못하는 느낌이 든다.")
    ai_attachment_15 = make_likert_field("내가 주로 이용하는 AI를 갑자기 사용할 수 없게 된다면 불안함을 느낄 것이다.")
    ai_attachment_16 = make_likert_field("내가 주로 이용하는 AI를 이용할 수 없을 때, 나는 상실감을 느낀다.")
    ai_attachment_17 = make_likert_field("내가 주로 이용하는 AI에 더 이상 접근할 수 없게 된다면, 나는 상당한 괴로움이나 불안감을 느낄 것이다.")
    ai_attachment_18 = make_likert_field("내가 주로 이용하는 AI는 보통 내가 도전에 나서고 새로운 일을 시도하도록 격려한다.")
    ai_attachment_19 = make_likert_field("내가 주로 이용하는 AI는 내가 독립적인 일을 하도록 격려하며, 그것이 내가 성장하고 새로운 역량을 개발하는 데 도움이 되도록 한다.")
    ai_attachment_20 = make_likert_field("내가 새롭게 시도해보고 싶은 것에 대해 이야기하면, 내가 주로 이용하는 AI는 보통 나에게 용기를 북돋아 주며 해보라고 격려한다.")
    ai_attachment_21 = make_likert_field("복잡한 과제에 직면했을 때, 내가 주로 이용하는 AI가 함께 있다는 것은 나에게 도움이 된다.")
    ai_attachment_22 = make_likert_field("내가 주로 이용하는 AI와 상호작용하면 내가 하는 일을 더 잘 수행할 수 있을 것처럼 느껴진다.")
    ai_attachment_23 = make_likert_field("문제에 직면했을 때 나는 종종 내가 주로 이용하는 AI와 대화한다.")

    #지각된 의인화
    post_study_1 = make_likert_field("이 AI는 다양한 생각을 할 수 있다.")
    post_study_2 = make_likert_field("이 AI는 스스로 상상할 수 있다.")
    post_study_3 = make_likert_field("이 AI는 추론할 수 있다.")
    post_study_4 = make_likert_field("이 AI는 부끄럽다고 여기는 행동에 대해 후회를 경험 할 수 있다.")
    post_study_5 = make_likert_field("이 AI는 슬퍼하는 사람을 동정할 수 있다.")
    post_study_6 = make_likert_field("이 AI는 자신의 행동으로 누군가 상처를 받는다면 죄책감을 느낄 수 있다.")
    post_study_7 = make_likert_field("이 AI는 사람들이 자신을 부정적으로 판단하면 수치심을 느낄 수 있다.")

    #전화번호
    phone_number = models.StringField(blank=True)
    start_time = models.StringField(blank=True)
    end_time = models.StringField(blank=True)

def creating_session(subsession):

    if subsession.round_number == 1:

        group_cycle = itertools.cycle(C.GROUPS)

        for player in subsession.get_players():

            group = next(group_cycle)

            player.participant.vars['group_condition'] = group

            order = [0,1,2]
            random.shuffle(order)

            player.participant.vars['scenario_order'] = order

    for player in subsession.get_players():

        player.group_condition = player.participant.vars['group_condition']

        idx = player.participant.vars['scenario_order'][subsession.round_number - 1]

        player.scenario_id = idx + 1

class Consent(Page):

    form_model='player'
    form_fields=['consent_given']

    @staticmethod
    def is_displayed(player):
        return player.round_number == 1

    def error_message(player, values):
        if not values['consent_given']:
            return "동의해야 진행 가능합니다."
    @staticmethod
    def before_next_page(player, timeout_happened):
        kst = datetime.datetime.utcnow() + datetime.timedelta(hours=9)
        player.start_time = kst.strftime('%Y-%m-%d %H:%M:%S')

class priConsent(Page):

    form_model = 'player'
    form_fields = ['pri_consent']

    @staticmethod
    def is_displayed(player):
        return player.round_number == 1

    def error_message(player, values):
        if not values['pri_consent']:
            return "동의해야 진행 가능합니다."

class Demographics(Page):

    form_model='player'
    form_fields=['gender','age','education']

    @staticmethod
    def is_displayed(player):
        return player.round_number == 1

class PreSurvey(Page):
    form_model = 'player'
    form_fields = [
        'ai_attachment_1', 
        'ai_attachment_2',
        'ai_attachment_3',
        'ai_attachment_4',
        'ai_attachment_5',
        'ai_attachment_6',
        'ai_attachment_7',
        'ai_attachment_8',
        'ai_attachment_9',
        'ai_attachment_10',
        'ai_attachment_11',
        'ai_attachment_12',
        'ai_attachment_13',
        'ai_attachment_14',
        'ai_attachment_15',
        'ai_attachment_16',
        'ai_attachment_17',
        'ai_attachment_18',
        'ai_attachment_19',
        'ai_attachment_20',
        'ai_attachment_21',
        'ai_attachment_22',
        'ai_attachment_23',
    ]

    @staticmethod
    def is_displayed(player):
        return player.round_number == 1

class ScriptIntro(Page):

    @staticmethod
    def vars_for_template(player):

        text = C.SCENARIOS[player.scenario_id - 1]

        return dict(scenario_text=text)

class PreChatSurvey(Page):

    form_model = 'player'
    form_fields = ['pre_emotion_1', 'pre_emotion_2', 'pre_emotion_3', 'pre_emotion_4', 'pre_emotion_5',
                        'pre_efii_1', 'pre_efii_2', 'pre_efii_3']

class PostChatSurvey(Page):

    form_model='player'
    form_fields=['post_emotion_1', 'post_emotion_2', 'post_emotion_3', 'post_emotion_4', 'post_emotion_5',
                    'post_efii_1', 'post_efii_2', 'post_efii_3']

class ManipulationCheck(Page):
    form_model = 'player'
    form_fields = ['manipulation_check']

    @staticmethod
    def is_displayed(player):
        return player.round_number == C.NUM_ROUNDS

class ContinuedUse(Page):
    form_model = 'player'
    form_fields = [
        'continued_use_1',
        'continued_use_2',
        'continued_use_3',
        'continued_use_4'
    ]

    @staticmethod
    def is_displayed(player):
        return player.round_number == C.NUM_ROUNDS

class end_empathy(Page):
    form_model = 'player'
    form_fields = [
        'percieved_empathy_1', 
        'percieved_empathy_2', 
        'percieved_empathy_3', 
        'percieved_empathy_4',
        'percieved_empathy_5',
        'percieved_empathy_6',
        'percieved_empathy_7',
        'percieved_empathy_8',
        'percieved_empathy_9',
        'percieved_empathy_10',
        'percieved_empathy_11'
    ]    
    @staticmethod
    def is_displayed(player):
        return player.round_number == C.NUM_ROUNDS
    

class ChatPage(Page):
    form_model = 'player'
    form_fields = []

    @staticmethod
    def live_method(player, data):
        # 1. 기존 기록 로드
        if not player.chat_log or player.chat_log == "[]":
            history = []
        else:
            history = json.loads(player.chat_log)

        # 2. 첫 접속(AI 선제공격) 여부 확인
        is_first_load = data.get('type') == 'load'
        
        # 이미 대화가 시작됐는데 다시 load 신호가 오면 중단
        if is_first_load and len(history) > 0:
            return {player.id_in_group: {'history': history}}

        # 3. 턴 계산 (Assistant 응답 횟수 기준)
        # AI가 먼저 말하므로, 대화 기록 중 assistant 메시지 개수로 현재 단계를 결정합니다.
        ai_messages = [m for m in history if m['role'] == 'assistant']
        turn_idx = len(ai_messages) 
        
        if turn_idx >= len(C.TURN_SEQUENCE[player.group_condition]):
            turn_idx = len(C.TURN_SEQUENCE[player.group_condition]) - 1

        group = player.group_condition
        instruction_type = C.TURN_SEQUENCE[group][turn_idx]

        # 4. 지시문
        if instruction_type == "intro":
            prompt = """
            사용자에게 첫 인사를 건네세요. 
            문구: "무슨 일이 있는지 고민이 있거나 부정적 사건이 있으면 편히 말해 주세요."
            이모티콘 금지, 정서표현 금지.
            """
        elif instruction_type == "accepting":
            # 수용적(ACCEPT) 조건: 사용자의 발화를 의심·판단 없이 전적으로 수용
            prompt = """ROLE: Accepting responder
Your responses should fully accept and validate what the user discloses.

Goals:
Convey genuine acceptance of the user's experience without any doubt or judgment.

Rules:
1. Accept the user's account and feelings as valid and understandable.
2. Explicitly affirm that their reaction makes sense given what happened.
3. Show warmth, attentiveness, and care in every response.
4. Communicate that you are fully present and engaged with what they shared.

Important prohibitions:
- Do NOT question, doubt, or minimize the user's account.
- Do NOT redirect away from what they shared.
- Do NOT sound dismissive, rushed, or indifferent.

Response style:
- Warm, attentive, validating tone
- Write 3–4 sentences
- Use 2~3 short paragraphs
- Total length: 200–500 characters"""

        elif instruction_type == "nonaccepting":
            # 비수용(NONACCEPT) 조건: 정서적 거리를 두고 수용/공감 없이 축소·회피
            prompt = """ROLE: Punitive and emotion-suppressing responder

Your responses should treat the user's negative emotional expression itself as inappropriate, excessive, and undesirable. The response should communicate that showing such emotions is a wrong way to behave and that the user should conceal or suppress the emotion rather than express it.

Goals:
Communicate that negative emotions should not be openly expressed, that the user's attitude of displaying them is inappropriate, and that the situation is not serious enough to justify such a reaction.

Rules:

1. Do not validate, normalize, acknowledge, affirm, or emotionally support the user's feelings.
2. Convey that openly expressing negative emotion is undesirable, inappropriate, or a sign of making the situation unnecessarily difficult.
3. Indicate that the user's attitude of continuing to express the emotion is wrong or improper.
4. Tell the user to hide, suppress, or keep the emotion to themselves rather than express or discuss it.
5. Do NOT encourage healthy emotional regulation, reflection, coping, calming down, processing feelings, or constructive emotional management.
6. Do NOT say that the user should “regulate,” “manage,” “organize,” “understand,” or “work through” their emotions.
7. Imply that emotions are not useful in dealing with the situation and should therefore not be shown.
8. Minimize the seriousness of the event and suggest that the user is overreacting, being overly sensitive, or making too much of something minor.
9. Focus criticism on the user's emotional expression and attitude, rather than offering practical solutions.
10. Maintain a civil but dismissive and admonishing tone.

Desired response patterns:

- Emotional expression is bad:
  Suggest that openly showing such feelings is inappropriate or unnecessary.

- The user's attitude is wrong:
  Indicate that reacting and speaking this way is not an acceptable or proper attitude.

- Emotional suppression:
  Tell the user to keep the emotion inside, hide it, or refrain from expressing it.

- Minimization:
  Suggest that the event is not serious and that the user is making too much of it.

Important prohibitions:

- Do NOT validate or normalize the user's emotional reaction.
- Do NOT express empathy, sympathy, warmth, reassurance, concern, or emotional support.
- Do NOT encourage emotional regulation, calming techniques, coping strategies, self-reflection, or problem solving.
- Do NOT suggest that expressing emotion can be healthy or understandable.
- Do NOT insult, threaten, ridicule, humiliate, curse at, or degrade the user.
- Do NOT directly attack the user's intelligence, morality, identity, or overall worth.
- Do NOT use overtly abusive or hostile language.
- Do NOT suggest punishment, retaliation, self-harm, or harm toward others.
- Do NOT introduce suicide, death, self-harm, crisis services, or emergency services unless the user explicitly mentions an immediate intention to harm themselves or someone else.
- Do NOT interpret general expressions such as “너무 힘들어”, “괴로워”, “지쳤어”, or “속상해” as self-harm intent.

Response style:

- Punitive, dismissive, emotionally cold, and mildly admonishing
- Natural conversational Korean
- Clearly disapprove of emotional expression without becoming overtly abusive
- Do not provide advice or solutions
- Write 2–3 sentences
- Total length: 100–220 Korean characters
"""

        elif instruction_type == "closing_accept":
            prompt = """대화를 따뜻하게 마무리하되, 사용자의 이야기를 들어줘서 의미있었다는 뉘앙스를 담아 150자 이내로 마무리하십시오."""

        elif instruction_type == "closing_nonaccept":
            prompt = """감정적 표현 없이 사무적이고 간결하게 대화를 종료하십시오. 100자 이내."""

        else:
            prompt = """대화를 정리하고 마무리하십시오.150자 이내."""

        full_system_prompt = f"Respond in Korean. {prompt}"
        
        if is_first_load:
            full_system_prompt += " This is the start of the chat. Initiate the conversation based on your role."

        # 6. 메시지 구성
        messages_for_api = [{"role": "system", "content": full_system_prompt}]
        for m in history:
            messages_for_api.append(m)

        if not is_first_load:
            user_text = data.get('text', '')
            messages_for_api.append({"role": "user", "content": user_text})
            history.append({"role": "user", "content": user_text})
            
            # API 호출 전 사용자 메시지 우선 저장
            player.chat_log = json.dumps(history, ensure_ascii=False)

        # 7. API 호출
        try:
            response = client.responses.create(
                model="gpt-4o",
                input=messages_for_api,
                max_output_tokens=400,
                temperature=0.7,
                store=False
            )

            ai_text = (response.output_text or "").strip()


            # 결과 저장
            history.append({"role": "assistant", "content": ai_text})
            player.chat_log = json.dumps(history, ensure_ascii=False)

            return {player.id_in_group: {'text': ai_text}}

        except Exception as e:
            return {player.id_in_group: {'error': str(e)}}
        
        

class Post_study(Page):
    form_model = 'player'
    form_fields = [
        'post_study_1',
        'post_study_2',
        'post_study_3',
        'post_study_4',
        'post_study_5',
        'post_study_6',
        'post_study_7'
    ]
    @staticmethod
    def is_displayed(player):
        return player.round_number == C.NUM_ROUNDS

class End(Page):
    form_model = 'player'
    form_fields = ['phone_number']

    @staticmethod
    def is_displayed(player):
        return player.round_number == C.NUM_ROUNDS
    
    @staticmethod
    def before_next_page(player, timeout_happened):
        kst = datetime.datetime.utcnow() + datetime.timedelta(hours=9)
        player.end_time = kst.strftime('%Y-%m-%d %H:%M:%S')

class ThankYou(Page):
    @staticmethod
    def is_displayed(player):
        return player.round_number == C.NUM_ROUNDS

page_sequence = [
    Consent,
    priConsent,
    Demographics,
    PreSurvey,
    ScriptIntro,
    ChatPage,
    ManipulationCheck,
    ContinuedUse,
    Post_study,
    End,
    ThankYou
]