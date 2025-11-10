#!/bin/bash

CONTAINER_NAME="ollama"
IMAGE_NAME="ollama/ollama"

init_ollama() {
    echo "Comprobando el estado del contenedor..."
    if docker ps --filter "name=$CONTAINER_NAME" --format "{{.Names}}" | grep -w "$CONTAINER_NAME" > /dev/null; then
        echo "El contenedor '$CONTAINER_NAME' está corriendo."

    elif docker ps -a --filter "name=$CONTAINER_NAME" --format "{{.Names}}" | grep -w "$CONTAINER_NAME" > /dev/null; then
        echo "Iniciando el contenedor '$CONTAINER_NAME'"
        docker start "$CONTAINER_NAME"

    else
        if docker images -q $IMAGE_NAME; then
            echo "El contenedor no existe, cargando imagen e iniciando contenedor..."
            docker run -d -v ollama:/root/.ollama -p 11444:11444 --name "$CONTAINER_NAME" "$IMAGE_NAME"
        else
            echo "La imagen no existe, descargando imagen..."
            docker pull ollama/ollama
            docker run -d -v ollama:/root/.ollama -p 11444:11444 --name "$CONTAINER_NAME" "$IMAGE_NAME"
        fi
    fi

    if docker ps --filter "name=$CONTAINER_NAME" --format "{{.Names}}" | grep -w "$CONTAINER_NAME" > /dev/null; then
        echo "Ejecutando comando en el contenedor..."
        docker exec -d -it ollama ollama run llama3
    else
        echo "El contenedor '$CONTAINER_NAME' ya esta corriendo."
    fi
}

finally_ollama() {
    if docker ps --filter "name=$CONTAINER_NAME" --format "{{.Names}}" | grep -w "$CONTAINER_NAME" > /dev/null; then
        echo "Deteniendo el contenedor '$CONTAINER_NAME'"
        docker stop "$CONTAINER_NAME"
    else 
        echo "El contenedor '$CONTAINER_NAME' no está en ejecución."
    fi
}

if [ "$1" == "init_ollama" ]; then
    init_ollama
elif [ "$1" == "finally_ollama" ]; then
    finally_ollama
else
    echo "Función no reconocida"
    exit 1
fi

#echo "Mostrando los logs del contenedor..."
#docker logs "$CONTAINER_NAME"
