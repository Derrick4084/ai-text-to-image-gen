import sagemaker
import boto3
from sagemaker import script_uris
from sagemaker import image_uris 
from sagemaker import model_uris
from sagemaker.jumpstart.notebook_utils import list_jumpstart_models


# def get_model_uris(model_id, model_version, scope, instance_type, region_name):
    
#     MODEL_ID = model_id
#     MODEL_VERSION = model_version
#     SCOPE = scope
#     REGION = region_name
#     INSTANCE_TYPE = instance_type

#     inference_image_uri = image_uris.retrieve(region=REGION, 
#             framework=None,
#             model_id=MODEL_ID, 
#             model_version=MODEL_VERSION, 
#             image_scope=SCOPE, 
#             instance_type=INSTANCE_TYPE)
    
#     inference_model_uri = model_uris.retrieve(model_id=MODEL_ID, 
#             model_version=MODEL_VERSION, 
#             model_scope=SCOPE)
    
#     inference_source_uri = script_uris.retrieve(model_id=MODEL_ID, 
#             model_version=MODEL_VERSION, 
#             script_scope=SCOPE)
    
#     model_bucket_name = inference_model_uri.split("/")[2]
#     model_bucket_key = "/".join(inference_model_uri.split("/")[3:8]) + "/"
#     model_docker_image = inference_image_uri

#     return {"model_bucket_name": model_bucket_name, "model_bucket_key": model_bucket_key,
#             "model_docker_image": model_docker_image, "instance_type": INSTANCE_TYPE,
#             "inference_source_uri": inference_source_uri, "region_name": REGION}



# session = sagemaker.Session()

def get_model_uris(model_id,model_version,model_task_type,instance_type,region_name):
    
    FILTER = f"task == {model_task_type}"
    #txt2img_models = list_jumpstart_models(filter=FILTER)
    
    MODEL_VERSION = model_version  # latest
    SCOPE = "inference"

    inference_image_uri = image_uris.retrieve(region=region_name, 
                                          framework=None,
                                          model_id=model_id, 
                                          model_version=MODEL_VERSION, 
                                          image_scope=SCOPE, 
                                          instance_type=instance_type)
    
    inference_model_uri = model_uris.retrieve(model_id=model_id, 
                                          model_version=MODEL_VERSION, 
                                          model_scope=SCOPE)
    
    inference_source_uri = script_uris.retrieve(model_id=model_id, 
                                            model_version=MODEL_VERSION, 
                                            script_scope=SCOPE)

    model_bucket_name = inference_model_uri.split("/")[2]
    model_bucket_key = "/".join(inference_model_uri.split("/")[3:])
    model_docker_image = inference_image_uri

    return {"model_bucket_name":model_bucket_name, "model_bucket_key": model_bucket_key, \
            "model_docker_image":model_docker_image, "instance_type":instance_type, \
                "inference_source_uri":inference_source_uri, "region_name":region_name}