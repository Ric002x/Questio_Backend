from rest_framework.exceptions import ValidationError


class AtivicityCreateValidator:
    def __init__(self, data: dict):
        self.data = data
        self.errors = {}

    def set_error(self, field: str, message: str, code="invalid"):
        self.errors.setdefault(field, {
            "message": message,
            "code": code
        })

    def validate(self):
        self.validate_prompt()

        if self.errors:
            raise ValidationError(self.errors)

        return self.data

    def validate_prompt(self):
        prompt = self.data.get("prompt")

        if not prompt:
            self.set_error(
                field="prompt",
                message="Campo obrigatório",
                code="required"
            )
            return

        if len(prompt) < 10:
            self.set_error(
                field="prompt",
                message="Mínimo de 10 caracteres necessário",
                code="invalid"
            )


class ActivityJSONValidator:
    def __init__(self, data: dict):
        self.data = data
        self.errors = {}

    def set_error(self, field: str, message: str, code="invalid"):
        self.errors.setdefault(field, {
            "message": message,
            "code": code
        })

    def validate(self):
        self.validate_json()

        if self.errors:
            raise ValidationError(self.errors)

        return self.data

    def validate_json(self):
        if not isinstance(self.data, dict):
            self.set_error("activity", "O conteúdo deve ser um objeto JSON.")
            return

        activity = self.data.get("activity")

        if not isinstance(activity, dict):
            self.set_error(
                "activity",
                "Envie um objeto de atividade válido.",
                "required"
            )
            return

        title = activity.get("title")

        if not isinstance(title, str) or not title.strip():
            self.set_error(
                "activity_title",
                "A atividade está com título vazio.",
                "required"
            )

        questions = activity.get("questions")

        if not isinstance(questions, list) or not questions:
            self.set_error(
                "activity_questions",
                "A atividade precisa possuir uma lista de questões.",
                "required"
            )
            return

        for index, question in enumerate(questions):
            if not isinstance(question, dict):
                self.set_error(
                    f"question_{index}",
                    "A questão deve ser um objeto válido."
                )
                continue

            tipo = question.get("tipo")
            text = question.get("question")

            if not isinstance(text, str) or not text.strip():
                self.set_error(
                    f"question_{index}",
                    "O enunciado da questão é obrigatório.",
                    "required"
                )

            if tipo == "subjetiva":
                self.validate_subjective(question, index)

            elif tipo == "objetiva":
                self.validate_objective(question, index)

            else:
                self.set_error(
                    f"question_{index}_tipo",
                    "Tipo de questão inválido."
                )

    def validate_subjective(self, question, index):
        lines = question.get("lines")

        if not isinstance(lines, int) or isinstance(lines, bool) or lines <= 0:
            self.set_error(
                f"question_{index}_lines",
                "Informe um número válido de linhas.",
                "required"
            )

    def validate_objective(self, question, index):
        options = question.get("options")

        if not isinstance(options, list) or not options:
            self.set_error(
                f"question_{index}_options",
                "Informe as alternativas da questão.",
                "required"
            )
            return

        for option_index, option in enumerate(options):
            if not isinstance(option, dict):
                self.set_error(
                    f"question_{index}_option_{option_index}",
                    "Alternativa inválida."
                )
                continue

            key = option.get("key")
            text = option.get("text")

            if key is None or not isinstance(text, str) or not text.strip():
                self.set_error(
                    f"question_{index}_option_{option_index}",
                    "Cada alternativa deve possuir key e texto válidos."
                )


class ActivityUpdateValidator:
    def __init__(self, data):
        self.data = data
        self.errors = {}

    def set_error(self, field: str, message: str, code="invalid"):
        self.errors.setdefault(field, {
            "message": message,
            "code": code
        })

    def validate(self):
        self.validate_activity()
        self.validate_id()

        if self.errors:
            raise ValidationError(self.errors)

        return self.data

    def validate_id(self):
        try:
            id = int(self.data.get("id"))
        except Exception:
            self.set_error(
                field="id",
                message="Valor de id inválido"
            )
            return

        if not id:
            self.set_error(
                field="id",
                message="Necessário enviar o id da atividade",
                code="required"
            )

    def validate_activity(self):
        activity = self.data.get("activity")

        if not activity:
            self.set_error(
                field="activity",
                message="Necessário enviar o JSON atividade",
                code="required"
            )
