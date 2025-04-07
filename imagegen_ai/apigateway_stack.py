from aws_cdk import (
    aws_apigateway as _apigateway,
    aws_lambda as lambda_,
    RemovalPolicy,
    Stack,
    CfnOutput,
    Fn
)
from constructs import Construct
from construct.create_lambda import LambdaCreator

class ApiGatewayStack(Stack):

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        endpoint_name = Fn.import_value("EndpointName")
        web_bucket_name = Fn.import_value("StaticWebBucket")

        numpy_lambda_layer = lambda_.LayerVersion.from_layer_version_arn(self, "numpy-layer",
            layer_version_arn="arn:aws:lambda:us-east-1:336392948345:layer:AWSSDKPandas-Python310:23"
        )

        pillow_lambda_layer = lambda_.LayerVersion(self, "pillow-layer]",
            removal_policy=RemovalPolicy.DESTROY,
            compatible_runtimes=[lambda_.Runtime.PYTHON_3_10],
            code=lambda_.Code.from_asset("layers/pillow.zip"),
            layer_version_name="pillow-layer",
        )
   
        classifier_lambda = LambdaCreator(self, "classifier-function",
                lambda_name="classifier",
                code="lambda/classify",
                layers=[numpy_lambda_layer, pillow_lambda_layer],
                env_vars={
                    "SAGEMAKER_ENDPOINT_NAME": endpoint_name,
                    "IMAGE_BUCKET_NAME": web_bucket_name                   
                }
            )


        image_lambda = LambdaCreator(self, "image-function",
                lambda_name="image",
                code="lambda/image",
                env_vars={
                    "IMAGE_BUCKET_NAME": web_bucket_name
                }
            )
                
        moderate_lambda = LambdaCreator(self, "moderate-function",
                lambda_name="moderate",
                code="lambda/moderate",
                layers=[numpy_lambda_layer, pillow_lambda_layer],
                env_vars={
                    "SAGEMAKER_ENDPOINT_NAME": endpoint_name,
                    "IMAGE_BUCKET_NAME": web_bucket_name
                }
            )
               
        toxicity_lambda = LambdaCreator(self, "toxicity-function",
                lambda_name="toxicity",
                code="lambda/toxicity",
                env_vars={
                    "THRESHOLD": "0.4"
                },
            )
        
        api_gateway = _apigateway.RestApi(self, "imagegen-ai-api",
            rest_api_name="imagegen-ai-api",
            deploy_options=_apigateway.StageOptions(stage_name="prod"),
            endpoint_types=[_apigateway.EndpointType.REGIONAL],
            cloud_watch_role=True,
            cloud_watch_role_removal_policy=RemovalPolicy.DESTROY,
            deploy=True,
        )

        api_gateway.root.add_cors_preflight(
            allow_origins=_apigateway.Cors.ALL_ORIGINS,
            allow_methods=_apigateway.Cors.ALL_METHODS,
            allow_headers=_apigateway.Cors.DEFAULT_HEADERS,
            status_code=204
        )
              
        classifier = api_gateway.root.add_resource(
            'classifier',
            default_cors_preflight_options=_apigateway.CorsOptions(
                allow_origins=_apigateway.Cors.ALL_ORIGINS,
                allow_methods=_apigateway.Cors.ALL_METHODS,
                allow_headers=_apigateway.Cors.DEFAULT_HEADERS,
                status_code=204
            )
        )
        classifier.add_method(
            'GET',
            _apigateway.LambdaIntegration(
                handler=image_lambda.return_lambda,
                proxy=True,
                integration_responses=[
                    _apigateway.IntegrationResponse(
                        status_code="200",
                        response_parameters={
                            'method.response.header.Access-Control-Allow-Origin': "'*'"
                        }
                    )                           
                ]               
            ),
            method_responses=[
                _apigateway.MethodResponse(
                    status_code="200",
                    response_parameters={
                        'method.response.header.Access-Control-Allow-Origin': True
                    }
                )
            ]
        )
        
        classifier.add_method(
            'POST',
            _apigateway.LambdaIntegration(
                handler=classifier_lambda.return_lambda,
                proxy=True,
                integration_responses=[
                    _apigateway.IntegrationResponse(
                        status_code="200",
                        response_parameters={
                            'method.response.header.Access-Control-Allow-Origin': "'*'",
                            'method.response.header.Access-Control-Allow-Headers': "'*'",
                            'method.response.header.Access-Control-Allow-Methods': "'*'"
                        }
                    )                           
                ]              
           ),
            method_responses=[
                _apigateway.MethodResponse(
                    status_code="200",
                    response_parameters={
                        'method.response.header.Access-Control-Allow-Origin': True,
                        'method.response.header.Access-Control-Allow-Headers': True,
                        'method.response.header.Access-Control-Allow-Methods': True
                    }
                )
            ]
        )

        toxicity = classifier.add_resource(
            'checkToxicity',
            default_cors_preflight_options=_apigateway.CorsOptions(
                allow_origins=_apigateway.Cors.ALL_ORIGINS,
                allow_methods=_apigateway.Cors.ALL_METHODS,
                allow_headers=_apigateway.Cors.ALL_METHODS,
                status_code=204
            )
        )
        
        toxicity.add_method(
            'POST',
            _apigateway.LambdaIntegration(
                handler=toxicity_lambda.return_lambda,
                proxy=True,
                integration_responses=[
                    _apigateway.IntegrationResponse(
                        status_code="200",
                        response_parameters={
                            'method.response.header.Access-Control-Allow-Origin': "'*'",
                            'method.response.header.Access-Control-Allow-Headers': "'*'",
                            'method.response.header.Access-Control-Allow-Methods': "'*'"
                        }
                    )                           
                ]               
            ),
            method_responses=[
                _apigateway.MethodResponse(
                    status_code="200",
                    response_parameters={
                        'method.response.header.Access-Control-Allow-Origin': True,
                        'method.response.header.Access-Control-Allow-Headers': True,
                        'method.response.header.Access-Control-Allow-Methods': True
                    }
                )
            ]
        )

        moderate = classifier.add_resource(
            'moderateContent',
            default_cors_preflight_options=_apigateway.CorsOptions(
                allow_origins=_apigateway.Cors.ALL_ORIGINS,
                allow_methods=_apigateway.Cors.ALL_METHODS,
                allow_headers=_apigateway.Cors.DEFAULT_HEADERS,
                status_code=204
            )
        )
        moderate.add_method(
            'GET',
            _apigateway.LambdaIntegration(
                handler=image_lambda.return_lambda,
                proxy=True,
                integration_responses=[
                    _apigateway.IntegrationResponse(
                        status_code="200",
                        response_parameters={
                            'method.response.header.Access-Control-Allow-Origin': "'*'",
                            'method.response.header.Access-Control-Allow-Headers': "'*'",
                            'method.response.header.Access-Control-Allow-Methods': "'*'"
                        }
                    )                           
                ]               
            ),
            method_responses=[
                _apigateway.MethodResponse(
                    status_code="200",
                    response_parameters={
                        'method.response.header.Access-Control-Allow-Origin': True,
                        'method.response.header.Access-Control-Allow-Headers': True,
                        'method.response.header.Access-Control-Allow-Methods': True
                    }
                )
            ]
        )
        
        moderate.add_method(
            'POST',
            _apigateway.LambdaIntegration(
                handler=moderate_lambda.return_lambda,
                proxy=True,
                integration_responses=[
                    _apigateway.IntegrationResponse(
                        status_code="200",
                        response_parameters={
                            'method.response.header.Access-Control-Allow-Origin': "'*'",
                            'method.response.header.Access-Control-Allow-Headers': "'*'",
                            'method.response.header.Access-Control-Allow-Methods': "'*'"
                        }
                    )                           
                ]               
            ),
            method_responses=[
                _apigateway.MethodResponse(
                    status_code="200",
                    response_parameters={
                        'method.response.header.Access-Control-Allow-Origin': True,
                        'method.response.header.Access-Control-Allow-Headers': True,
                        'method.response.header.Access-Control-Allow-Methods': True
                    }
                )
            ]
        )

        CfnOutput(self, "ApiGateWayURL", 
                  value=f"{api_gateway.url}classifier/",
                  export_name="ApiGateWayURL")
        
        
    
