
# Text-to-Image project!

model: model-txt2img-stabilityai-stable-diffusion-v2-fp16

# Setup

1. cdk deploy GenerativeAiTxt2ImgEndpointStack

2. cdk deploy CloudfrontStack

3. cdk deploy ApiGatewayStack

4. Paste the cloudfront url in your browser

5. Paste apigateway url into the webpage
   example: https://<api gateway url>/classifier/

6. Add your prompt in the text box

7. If your prompt is toxic it will not create the image
