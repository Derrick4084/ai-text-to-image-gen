# Text-to-Image Generator

A simple text-to-image application powered by the **Stability AI Stable Diffusion v2 FP16** model.

## Model

```
model-txt2img-stabilityai-stable-diffusion-v2-fp16
```

## Deployment

Deploy the AWS infrastructure in the following order:

### 1. Deploy the Generative AI Endpoint

```bash
cdk deploy GenerativeAiTxt2ImgEndpointStack
```

### 2. Deploy CloudFront

```bash
cdk deploy CloudfrontStack
```

### 3. Deploy the API Gateway

```bash
cdk deploy ApiGatewayStack
```

## Running the Application

1. After deployment, open the **CloudFront URL** in your web browser.
2. Copy the **API Gateway URL** from the deployment output.
3. Paste the API Gateway URL into the application when prompted.

Example:

```text
https://<api-gateway-url>/classifier/
```

4. Enter a text prompt describing the image you would like to generate.
5. Submit the prompt to generate your image.

## Content Moderation

The application performs prompt moderation before generating images.

* Safe prompts are forwarded to the image generation model.
* Toxic or unsafe prompts are rejected, and no image will be generated.

This helps prevent the creation of harmful or inappropriate content.

## Architecture

* **CloudFront** – Hosts and serves the web application.
* **API Gateway** – Exposes the backend API.
* **Generative AI Endpoint** – Hosts the Stability AI text-to-image model.
* **Comprehend** – Checks the prompt for toxic language before sending to model
* **Rekognition** – Checks for inappropriate images, if so image deleted.
* **Stable Diffusion v2 FP16** – Generates images from text prompts.

## Example Workflow

1. Deploy all CDK stacks.
2. Open the CloudFront URL.
3. Enter the API Gateway endpoint.
4. Type an image prompt.
5. Generate your image.
6. If the prompt violates the moderation policy, image generation is blocked.

