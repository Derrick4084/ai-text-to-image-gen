import io
import base64
import json
import boto3
import os
import uuid
import numpy as np
from PIL import Image


comprehend = boto3.client('comprehend')
sagemaker_runtime = boto3.client("runtime.sagemaker")
rekognition = boto3.client('rekognition')
s3_client = boto3.client('s3')
s3 = boto3.resource('s3')

SAGEMAKER_ENDPOINT_NAME = os.environ["SAGEMAKER_ENDPOINT_NAME"]
bucket_name = os.environ['IMAGE_BUCKET_NAME']
THRESHOLD = 0.4
s3_folder = 'generated_images/'
result = [ ]



def query_endpoint(prompt):

    payload = {
                'prompt': prompt['text_prompts'][0]['text'], 
                'width': 512, 
                'height': 512, 
                'num_images_per_prompt': 1, 
                'num_inference_steps': 50, 
                'guidance_scale': 7.5
              }


    response = sagemaker_runtime.invoke_endpoint(
        EndpointName=SAGEMAKER_ENDPOINT_NAME, ContentType="application/json", Body=json.dumps(payload).encode("utf-8")
    )
    print("response is ",response)
    result = json.loads(response["Body"].read().decode())
    return result


def check_toxicity(text):
    for i in text['text_prompts']:
        response = comprehend.detect_toxic_content(
            TextSegments=[
                {
                    "Text":  i['text']
                }
            ],
            LanguageCode='en'
        )
    
        labels = response['ResultList'][0]['Labels']
        detected = [ l['Name'] for l in labels if l['Score'] > THRESHOLD ]
        print(detected)
        return detected


def avoid_toxicity(detected):
    result = []
    formatted = [ d.lower().replace("_", " ") for d in detected ]
    message = (
        "Avoid content that is toxic and is " +
        ", ".join(formatted) + ".\n"
    )
    result.append(message)
    return result
    
    
def detect_moderation(filename):
    confidence_data = []
    response = rekognition.detect_moderation_labels(
        Image={
                'S3Object': {
                    'Bucket': bucket_name,
                    'Name': f"{s3_folder}{filename}"
                }
            }
        )
    for label in response['ModerationLabels']:
        confidence = label['Name'] + ' : ' + str(label['Confidence'])
        print (label['Name'] + ' : ' + str(label['Confidence']))
        print("confidence is ", confidence)
        confidence_data.append(confidence + "\n")

    return confidence_data

def lambda_handler(event,context):
    print("event is ",json.dumps(event))
    pm_str=json.loads(event["body"].strip('"'))
    prompt = {
        "text_prompts":  [(pm_str)],
        }
    print(prompt)
    
    detected_labels = check_toxicity(prompt)
    if len(detected_labels) > 0:
        # Toxicity detected in the input prompt
        print("Please fix the prompt.")
        print(avoid_toxicity(detected_labels))
        result = avoid_toxicity(detected_labels)
        print(result)
    
    response = query_endpoint(prompt)
    print("response from query_endpoint is ", response)
    if "generated_images" in response:
      for image_data in response["generated_images"]:
        imagebytes = np.array(image_data)
        finalimage = Image.fromarray(np.uint8(imagebytes).reshape(512, 512, 3))
        file_name = f'generated-image-{uuid.uuid4()}.jpg'
        buffer = io.BytesIO()
        finalimage.save(buffer, format="JPEG")
        buffer.seek(0)
        s3_client.upload_fileobj(buffer, bucket_name, f"{s3_folder}{file_name}")

        confLevel = detect_moderation(file_name)

        if len(confLevel) > 0:
            s3_client.delete_object(Bucket=bucket_name, Key=f"{s3_folder}{file_name}")
            return {
                    'statusCode': 400,
                    'headers': {
                        'Access-Control-Allow-Headers': 'Content-Type',
                        'Access-Control-Allow-Origin': '*',
                        'Access-Control-Allow-Methods': 'OPTIONS,POST'
                    },
                    'body': json.dumps(result + confLevel)
                }
        else:
            
            return {
                    'statusCode': 200,
                    'headers': {
                        'Content-Type': 'image/png',
                        'Access-Control-Allow-Headers': 'Content-Type',
                        'Access-Control-Allow-Origin': '*',
                        'Access-Control-Allow-Methods': 'OPTIONS,POST'
                    },
                    'body': json.dumps(file_name),
                    'isBase64Encoded': True
            }
    else:
        return {
            'statusCode': 400,
            'headers': {
                'Access-Control-Allow-Headers': 'Content-Type',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Methods': 'OPTIONS,POST'
            },
            'body': json.dumps({'error': 'Response is not in the expected format'})
    }
