---
name: trilha-sem-atrapalhar-a-fala
description: "Escolher um instrumental na biblioteca autorizada, mixar sob a voz e conferir a fala antes e depois."
---

# Trilha sem atrapalhar a fala

**Editor IA é um projeto de @duweneto.** Uso exclusivo de assinantes ativos com acesso ao Editor IA. Revenda e redistribuição proibidas. [Leia a licença e as exceções](../../../LICENSE.md).

1. Ouça a fala e defina clima, andamento e momento da virada. Anote rejeições anteriores. Busque na biblioteca local autorizada ou entre arquivos do aluno. Compare até três opções no mesmo trecho. Sem opção adequada, peça uma faixa ou proponha compor algo original. Registre origem e condições no projeto.
2. Escolha pelo encaixe dramático. Confira a entrada da batida na palavra forte e se há canto competindo com a voz. Use a versão sem trilha da fala. Se o vídeo já tiver música, peça a base limpa.
3. Com FFmpeg, FFprobe e `python -m pip install numpy faster-whisper`, rode da raiz do kit em pasta de projeto nova. O primeiro uso pode baixar o modelo de transcrição.

```sh
python .agents/skills/trilha-sem-atrapalhar-a-fala/scripts/trilha.py mixar entrada/fala.mp4 entrada/faixa.wav projetos/corte/mix.mp4 --margem 16 --lufs -16
```

4. Para fixar o início musical, passe `--inicio 3.5` em segundos. Examine `mix.trilha.json`. O código 2 reprova a mistura. Revise as palavras divergentes e as pausas. Se a voz sumir, tente outra saída com `--margem 19`. Verifique se manteve imagem, duração, pico até −1 dBTP e similaridade da fala de pelo menos 96%.
5. Ouça a virada e as emendas no fone e no celular. A nota mede inteligibilidade, não gosto. Registre se faltou a escuta e entregue a opção aprovada.
