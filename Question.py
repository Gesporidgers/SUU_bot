class Question:
    def __init__(self, text: str, question_type: int, correct_answer: str, note: str, answers: list[str]):  # Конструктор класса вопроса
        self.text = text
        self.question_type = question_type
        self.correct_answer = correct_answer
        self.answers = answers
        self.note = note

    @staticmethod
    def from_json(dct):
        """
        Вызыввается в методе ``json.loads`` в качестве функции для преобразования в объект класса
        :param dct: словарь, полученный из json
        :return: объект класса Question
        """
        return Question(dct['text'],dct['question_type'],dct['correct_answer'], dct['note'], dct['answers'])

    def __str__(self):
        if self.note == "":
            return f"{self.text}"
        else:
            return f"{self.text}\n\nПримечание: _{self.note}_"
