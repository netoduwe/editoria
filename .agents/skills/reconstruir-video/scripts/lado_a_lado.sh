# Uso: sh lado_a_lado.sh ref.mp4 recriacao.mp4 saida.mp4   (referência à esquerda, áudio da referência)
ffmpeg -v error -y -i "$1" -i "$2" -filter_complex "[0:v]scale=960:540,setsar=1[a];[1:v]scale=960:540,setsar=1[b];[a][b]hstack[v]" -map "[v]" -map 0:a? -c:v libx264 -crf 20 -c:a aac "$3"
