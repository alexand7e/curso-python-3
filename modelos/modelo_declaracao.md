# Texto-base da declaracao (modelo de "mala direta")

Este e o texto que o notebook `04_word_docx.ipynb` e o script `gerar_pacote.py`
usam para gerar uma declaracao `.docx` para CADA participante. As partes entre
`{{ }}` sao os "campos" que o Python troca pelos dados de cada linha da planilha.

---

SECRETARIA DE ESTADO DA EDUCACAO

DECLARACAO DE PARTICIPACAO

Declaramos, para os devidos fins, que **{{participante}}** participou do
**Modulo 2 - Automacao de Documentos com Python**, com carga horaria de 8 horas,
demonstrando nivel de conhecimento previo em Python igual a **{{exp_python}}**
(escala de 1 a 5) e prioridade declarada **{{prioridade}}** para o curso.

Interesse principal registrado: {{ideia_projeto}}

Teresina (PI), {{data}}.

_______________________________
Coordenacao do Curso

---

> Dica: este e so um ponto de partida. Para gerar um OFICIO, um MEMORANDO ou um
> CERTIFICADO do seu setor, troque este texto e os campos `{{ }}` e peca a IA para
> ajustar o codigo. Veja a secao "Melhore este projeto" no README.
