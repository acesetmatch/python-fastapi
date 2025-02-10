#!/usr/bin/env python
import pika
import json


def callback(ch, method, properties, body):
    message = json.loads(body)
    filename = message['filename']
    bounding_box = message['bounding_box']
    
    # Process the face detection job here
    print(f"Processing face detection for {filename} with bounding box: {bounding_box}")

def start_consumer(queue_name: str):
    connection = pika.BlockingConnection(pika.ConnectionParameters('localhost'))  # Adjust parameters as needed
    channel = connection.channel()
    channel.queue_declare(queue=queue_name)  # Ensure the queue exists

    channel.basic_consume(queue=queue_name, on_message_callback=callback, auto_ack=True)

    print('Waiting for messages. To exit press CTRL+C')
    channel.start_consuming()
