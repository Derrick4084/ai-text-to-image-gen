from aws_cdk import (
    Stack,
    aws_iam as _iam,
    CfnOutput
)
from constructs import Construct
from construct.create_endpoint import CreatEndpoint

class Txt2ImgEndpointStack(Stack):

    def __init__(self, scope: Construct, construct_id: str, modelinfo, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)


        role = _iam.Role(self, "Gen-AI-SageMaker-Policy", assumed_by=_iam.ServicePrincipal("sagemaker.amazonaws.com"))
        role.add_managed_policy(_iam.ManagedPolicy.from_aws_managed_policy_name("AmazonS3FullAccess"))
        
        sts_policy = _iam.Policy(self, "sm-deploy-policy-sts",
                                    statements=[_iam.PolicyStatement(
                                        effect=_iam.Effect.ALLOW,
                                        actions=[
                                            "sts:AssumeRole"
                                          ],
                                        resources=["*"]
                                    )]
                                )

        logs_policy = _iam.Policy(self, "sm-deploy-policy-logs",
                                    statements=[_iam.PolicyStatement(
                                        effect=_iam.Effect.ALLOW,
                                        actions=[
                                            "cloudwatch:PutMetricData",
                                            "logs:CreateLogStream",
                                            "logs:PutLogEvents",
                                            "logs:CreateLogGroup",
                                            "logs:DescribeLogStreams",
                                            "ecr:GetAuthorizationToken"
                                          ],
                                        resources=["*"]
                                    )]
                                )
        
        ecr_policy = _iam.Policy(self, "sm-deploy-policy-ecr",
                                    statements=[_iam.PolicyStatement(
                                        effect=_iam.Effect.ALLOW,
                                        actions=[
                                            "ecr:*",
                                          ],
                                        resources=["*"]
                                    )]
                                )
                                
        role.attach_inline_policy(sts_policy)
        role.attach_inline_policy(logs_policy)
        role.attach_inline_policy(ecr_policy)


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
                        "MMS_MAX_RESPONSE_SIZE": "20000000",
                        "SAGEMAKER_CONTAINER_LOG_LEVEL": "20",
                        "SAGEMAKER_PROGRAM": "inference.py",
                        "SAGEMAKER_REGION": modelinfo["region_name"],
                        "SAGEMAKER_SUBMIT_DIRECTORY": "/opt/ml/model/code"
                        # "HF_TASK": "text-to-image",
                        # "MMS_MAX_RESPONSE_SIZE": "20000000",
                        # "SAGEMAKER_CONTAINER_LOG_LEVEL": "20",
                        # "SAGEMAKER_PROGRAM": "inference.py",
                        # "SAGEMAKER_REGION": modelinfo["region_name"],
                        # "SAGEMAKER_SUBMIT_DIRECTORY": "/opt/ml/model/code",
                        },
                    deploy_enable = True
        )
        self.endpoint.node.add_dependency(role)

        CfnOutput(self, "EndpointName", value=self.endpoint.endpoint_name, export_name='EndpointName')