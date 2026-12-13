from pathlib import Path
from google import genai
from google.genai import types

client = genai.Client()

BASE_DIR = Path(__file__).parent


def load_prompt(version: str = "v1") -> str:
    path = BASE_DIR / f"activity_prompt_{version}.txt"
    return path.read_text(encoding="utf-8")


async def ia_activity_generate(client_text: str) -> dict:
    base_prompt = load_prompt("v1")
    prompt = base_prompt.format(client_text)

    activity_data: dict = {
        "title": "",
        "subject": "",
        "school_grade": {},
        "questions": [],
    }

    def set_title(text: str) -> dict:
        """Define o título principal do questionário no JSON."""
        activity_data["title"] = text
        return {"status": "ok", "title": text}

    def set_subject(subject: str) -> dict:
        """
        Define a matéria da atividade.

        Argumentos:
        - subject: str -> matéria da atividade (matemática, português...)
        """
        activity_data["subject"] = subject
        return {"status": "ok", "subject": subject}

    def set_school_grade(grade: int, level: str = "F") -> dict:
        """
        Define a série da aplicação da atividade.

        Argumentos:
        - grade: int -> Define a série da turma.
            Exemplos:
                > 1 = 1º série
                > 2 = 2º série...

        - level: str -> Define o nível da série da turma ["I", "F", "M", "EJA"]
            Exemplos:
                > I = Ensino Infantil
                > F = Ensino Fundamental
                > M = Ensino Médio
                > EJA = Ensino Jovens e Adultos
        """
        school_grade = {
            "grade": grade,
            "level": level
        }
        activity_data["school_grade"] = school_grade
        return {"status": "ok", "school_grade": school_grade}

    def add_objective_question(question: str, options: list[str], answer: int) -> dict:  # noqa: E501
        """
        Adiciona uma nova questão de múltipla escolha ao JSON do questionário.
        Cada questão deve ter 4 alternativas/options.

        Argumentos:
        - question: str -> enunciado da questão
        - options: list[str] -> alternativas da questão
            Exemplo:
                - ['alternativa_1', 'alternativa_2']
        - answer: int -> índice da resposta correta
            > (início em 1, ou seja, de 1 à N alternativas)
        """
        question_id = len(activity_data["questions"]) + 1
        options_list = [{"key": idx + 1, "text": opt}
                        for idx, opt in enumerate(options)]

        item = {
            "question_id": question_id,
            "type": "objetiva",
            "question": question,
            "options": options_list,
            "answer": answer,
        }
        activity_data["questions"].append(item)

        return {
            "status": "ok", "total_questions": len(activity_data["questions"])
        }

    def add_subjective_question(question: str, lines: int, answer: str) -> dict:  # noqa: E501
        """
        Adiciona uma questão subjetiva ao JSON do questionário.

        Argumentos:
        - question: str -> enunciado da questão
        - lines: int -> número de linhas para responder
        - answer: str -> resposta da questão
        """
        question_id = len(activity_data["questions"]) + 1

        item = {
            "question_id": question_id,
            "type": "subjetiva",
            "question": question,
            "lines": lines,
            "answer": answer,
        }
        activity_data["questions"].append(item)

        return {
            "status": "ok", "total_questions": len(activity_data["questions"])
        }

    tools_map = {
        "set_title": set_title,
        "set_subject": set_subject,
        "set_school_grade": set_school_grade,
        "add_objective_question": add_objective_question,
        "add_subjective_question": add_subjective_question,
    }

    # Lista efêmera apenas para o ciclo de tool calling desta requisição
    contents: list[types.Content | str] = [prompt]
    config = types.GenerateContentConfig(
        tools=[set_title, set_subject, set_school_grade,
               add_objective_question, add_subjective_question],
        temperature=0.2,
    )

    while True:
        response = await client.aio.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=contents,
            config=config,
        )

        if not response.function_calls:
            break

        if response.candidates and response.candidates[0].content:
            contents.append(response.candidates[0].content)

        response_parts: list[types.Part] = []
        for call in response.function_calls:
            fn = tools_map.get(str(call.name))
            args = dict(call.args) if call.args else {}

            if fn is None:
                result = {"error": f"Função desconhecida: {call.name}"}
            else:
                result = fn(**args)

            response_parts.append(
                types.Part.from_function_response(
                    name=str(call.name),
                    response={"result": result},
                )
            )

        contents.append(types.Content(role="user", parts=response_parts))

    return activity_data
