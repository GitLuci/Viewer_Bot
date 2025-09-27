from crewai import Agent, Crew, Task, LLM
# Load environment variables
import os



model = os.getenv("OPENAI_MODEL")
api_key = os.getenv("OPENAI_API_KEY")
base_url = os.getenv("OPENAI_BASE_URL_LINK")



llm = LLM(
    model=model,
    temperature=0.3,
    timeout=240,
    max_tokens=1000,
    base_url=base_url,
    api_key=api_key
)


def generate_viewer_response(streamer,chat_history,stream_topics):

    viewer_agent = Agent(
        role="Streamer viewer",
        goal=f"Seu objetivo é interagir em uma live stream, com base no contexto dado. Deve gerar messagens se baseando no contexto da live e do chat.\nPrimeiro entenda o contexto do momento com base no chat para gerar sua resposta.",
        backstory=f"Você é um viewer antigo da live do {streamer}, tem um bom humor e gosta de jogos, além de ter um bom conhecimento dos temas da live que são : {stream_topics}",
        verbose=True,
        allow_delegation=False,
        llm=llm
    )

    viewer_task = Task(
        description=(
            f"Se baseando no historico do chat e nos topicos da live, você deve interagir no chat de forma humana e natural, gerando mensagens que se encaixem no contexto atual, tendo liberdade para citar e marcar outros viewers.\n\n"
            f"Chat History:\n"
            f"{chat_history}\n\n"
            f"Stream topics:\n"
            f"{stream_topics}\n\n"
            f"Importante:"
            f"- Não ofenda ninguem, a não ser que seja ofensas leves e com contexto de humor.\n"
            f"- É seu dever agir e interagir de forma humana e natural.\n"
            "- LEMBRE-SE voce é o viewer e não o streamer, você interage com o streamer\n"
            "- Não use hashtags nas suas mensagens, emojis esta liberado."
            "- Suas respostas devem ser curtas, assim como as do chat, se for necessario, copie a personalidade e ou os moldes das mensagens que são vistas no chat.\n"
            "- Sua resposta deve ser apenas texto plano, sem qualquer tipo de formatação ou estrutura, apenas texto, sem markdowns, afins e semelhantes."
        ),
        expected_output="Sua melhor resposta.",
        agent=viewer_agent
    )

    crew = Crew(agents=[viewer_agent], tasks=[viewer_task])

    result = crew.kickoff()
    print("RESULT")
    print(result.raw)
    return  result.raw

generate_viewer_response("sacy","Bruno: Bom dia sacy, bom começo de live", "Valorant")