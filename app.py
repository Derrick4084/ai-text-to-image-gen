#!/usr/bin/env python3
import boto3

import aws_cdk as cdk

from datetime import datetime

from imagegen_ai.apigateway_stack import ApiGatewayStack
from imagegen_ai.cloudfront_stack import CloudfrontStack
from imagegen_ai.endpoint_stackv2 import Txt2ImgEndpointStack
# from imagegen_ai.endpoint_stack import GenerativeAiTxt2ImgEndpointStack
from construct.get_uris import get_model_uris


# MODEL_ID = 'model-imagegeneration-stabilityai-stable-diffusion-xl-base-1-0'
# MODEL_ID = 'model-txt2img-stabilityai-stable-diffusion-v2-1-base'
# MODEL_VERSION = '*'
# SCOPE = 'inference'
REGION = boto3.Session().region_name
# INSTANCE_TYPE = 'ml.g5.4xlarge'

TXT2IMG_MODEL_ID = "model-txt2img-stabilityai-stable-diffusion-v2-1-base"
TXT2IMG_MODEL_VERSION = "2.0.8"
TXT2IMG_INFERENCE_INSTANCE_TYPE = "ml.p3.2xlarge" #if your region does not support this instance type, try ml.g4dn.4xlarge 
TXT2IMG_MODEL_TASK_TYPE = "txt2img"
TXT2IMG_MODEL_INFO = get_model_uris(
    model_id=TXT2IMG_MODEL_ID,
    model_version=TXT2IMG_MODEL_VERSION,
    model_task_type=TXT2IMG_MODEL_TASK_TYPE, 
    instance_type=TXT2IMG_INFERENCE_INSTANCE_TYPE,
    region_name=REGION)

env=cdk.Environment(account=cdk.Aws.ACCOUNT_ID, region=cdk.Aws.REGION)

dt_string = datetime.now().strftime("%d-%m-%Y-%H-%M-%S")
MODEL_NAME = "sm-model" + dt_string
TXT2IMG_MODEL_INFO["model_name"] = MODEL_NAME



# modelinfo = get_model_uris(
#     model_id=MODEL_ID, 
#     model_version=MODEL_VERSION, 
#     scope=SCOPE, 
#     instance_type=INSTANCE_TYPE, 
#     region_name=REGION,
# )


app = cdk.App()

inference_stack = Txt2ImgEndpointStack(app, "Txt2ImgEndpointStack", modelinfo=TXT2IMG_MODEL_INFO, env=env)

# inference_stack = GenerativeAiTxt2ImgEndpointStack(app, "GenerativeAiTxt2ImgEndpointStack", modelinfo=TXT2IMG_MODEL_INFO, env=env)
cf_stack = CloudfrontStack(app, "CloudfrontStack", env=env)

apigw_stack = ApiGatewayStack(app, "ApiGatewayStack", env=env)
apigw_stack.add_dependency(cf_stack)

app.synth()
