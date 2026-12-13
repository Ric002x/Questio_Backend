from rest_framework.exceptions import ValidationError


class AtivicityCreateValidator:
    def __init__(self, data: dict):
        self.data = data
        self.errors = {}

    def set_error(self, field: str, detail: str, code="invalid"):
        self.errors.setdefault(field, {
            "detail": detail,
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
                detail="Campo obrigatório",
                code="required"
            )
            return

        if len(prompt) < 10:
            self.set_error(
                field="prompt",
                detail="Mínimo de 10 caracteres necessário",
                code="invalid"
            )


class ActivityUpdateValidator:
    def __init__(self, data):
        self.data = data
        self.errors = {}

    def set_error(self, field: str, detail: str, code="invalid"):
        self.errors.setdefault(field, {
            "detail": detail,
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
                detail="Valor de id inválido"
            )
            return

        if not id:
            self.set_error(
                field="id",
                detail="Necessário enviar o id da atividade",
                code="required"
            )

    def validate_activity(self):
        activity = self.data.get("activity")

        if not activity:
            self.set_error(
                field="activity",
                detail="Necessário enviar o JSON atividade",
                code="required"
            )
