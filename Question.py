class Question:
    def __init__(self, text: str, question_type: int, correct_answer: str, note: str, answers: list[str], explanation: str):  # Конструктор класса вопроса
        self.text = text
        self.question_type = question_type
        self.correct_answer = correct_answer
        self.answers = answers
        self.note = note
        self.explanation = explanation

    @staticmethod
    def from_json(dct):
        """
        Вызыввается в методе ``json.loads`` в качестве функции для преобразования в объект класса
        :param dct: словарь, полученный из json
        :return: объект класса Question
        """
        return Question(dct['text'],dct['question_type'],dct['correct_answer'], dct['note'], dct['answers'],dct['explanation'])

    def __str__(self):
        result = self.text + "\n"
        if self.question_type == 1:
            for i in range(len(self.answers)):
                result += f"{self.answers[i]}\n"
        if self.note != "":
            result += f"Примечание: _{self.note}_"
        return result