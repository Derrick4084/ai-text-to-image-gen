from aws_cdk import (
    Stack,
    aws_iam as _iam,
    CfnOutput
)
from constructs import Construct
from construct.create_endpoint import CreatEndpoint

class GenerativeAiTxt2ImgEndpointStack(Stack):

    def __init__(self, scope: Construct, construct_id: str, modelinfo, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        role = _iam.Role(self, "Gen-AI-SageMaker-Policy", 
                assumed_by=_iam.ServicePrincipal("sagemaker.amazonaws.com")
        )
        role.add_managed_policy(_iam.ManagedPolicy.from_aws_managed_policy_name("AmazonS3FullAccess"))
        
        role.add_to_policy(_iam.PolicyStatement(
                        effect=_iam.Effect.ALLOW,
                        actions=["sts:AssumeRole"],
                        resources=["*"]
                        ))
        role.add_to_policy(_iam.PolicyStatement(
                        effect=_iam.Effect.ALLOW,
                        actions=["cloudwatch:PutMetricData",
                                 "logs:CreateLogStream",
                                 "logs:PutLogEvents",
                                 "logs:CreateLogGroup",
                                 "logs:DescribeLogStreams",
                                 "ecr:GetAuthorizationToken"
                                ],
                        resources=["*"]
                        ))
        role.add_to_policy(_iam.PolicyStatement(
                    effect=_iam.Effect.ALLOW,
                    actions=["ecr:*"],
                    resources=["*"]
                    ))
        
        self.endpoint = CreatEndpoint(self, "TXT2IMG",
                    project_prefix = "GenerativeAi",              
                    role_arn= role.role_arn,
                    model_name = modelinfo["model_name"],
                    model_bucket_name = modelinfo["model_bucket_name"],
                    model_bucket_key = modelinfo["model_bucket_key"],
                    model_docker_image = modelinfo["model_docker_image"],
                    variant_name = "AllTraffic",
                    variant_weight = 1,
                    instance_count = 1,
                    instance_type = modelinfo["instance_type"],
                    environment = {
                            "HF_TASK": "text-to-image",
                            "MMS_MAX_RESPONSE_SIZE": "20000000",
                            # "SAGEMAKER_CONTAINER_LOG_LEVEL": "20",
                            # "SAGEMAKER_PROGRAM": "inference.py",
                            # "SAGEMAKER_REGION": modelinfo["region_name"],
                            # "SAGEMAKER_SUBMIT_DIRECTORY": "/opt/ml/model/code",
                        },
                    deploy_enable = True
        )
        self.endpoint.node.add_dependency(role)

        CfnOutput(self, "EndpointName", value=self.endpoint.endpoint_name, export_name='EndpointName')