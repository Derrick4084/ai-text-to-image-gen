#!/usr/bin/env python3
import os
import boto3

import aws_cdk as cdk

from datetime import datetime

from imagegen_ai.apigateway_stack import ApiGatewayStack
from imagegen_ai.cloudfront_stack import CloudfrontStack
from imagegen_ai.endpoint_stack import GenerativeAiTxt2ImgEndpointStack
from construct.get_uris import get_model_uris


# MODEL_ID = 'model-imagegeneration-stabilityai-stable-diffusion-xl-base-1-0'
MODEL_ID = 'model-txt2img-stabilityai-stable-diffusion-v2-fp16'
MODEL_VERSION = '2.0.0'
SCOPE = 'inference'
REGION = boto3.Session().region_name
INSTANCE_TYPE = 'ml.g5.4xlarge'

env=cdk.Environment(account='008543762315', region=REGION)

now = datetime.now()
dt_string = now.strftime("%d-%m-%Y-%H-%M-%S")
MODEL_NAME = "sm-model" + dt_string

modelinfo = get_model_uris(
    model_id=MODEL_ID, 
    model_version=MODEL_VERSION, 
    scope=SCOPE, 
    instance_type=INSTANCE_TYPE, 
    region_name=REGION,
)
modelinfo["model_name"] = MODEL_NAME

app = cdk.App()

inference_stack = GenerativeAiTxt2ImgEndpointStack(app, "GenerativeAiTxt2ImgEndpointStack", modelinfo=modelinfo, env=env)

cf_stack = CloudfrontStack(app, "CloudfrontStack", env=env)

apigw_stack = ApiGatewayStack(app, "ApiGatewayStack", env=env)
apigw_stack.add_dependency(cf_stack)
apigw_stack.add_dependency(inference_stack)

app.synth()
