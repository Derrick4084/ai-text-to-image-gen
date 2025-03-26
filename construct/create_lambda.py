from aws_cdk import (   
    aws_iam as _iam,   
    aws_logs as logs,
    aws_s3 as _s3,
    aws_lambda as _lambda, 
    Duration,
    Aws,
    RemovalPolicy,
)
from constructs import Construct


class LambdaCreator(Construct):

    @property
    def return_lambda(self):
        return self.lambda_function

    def __init__(self, scope: Construct, id: str, 
                 lambda_name: str,
                 code: str, 
                 env_vars: dict = None,
                 bucket: _s3.IBucket = None,
                 bucket_access: str = None,
                 layers: list = None,
                 **kwargs):
        super().__init__(scope, id, **kwargs)

        s3bucket = bucket
        s3access = bucket_access
        lambda_function_name = lambda_name
        code_path = code
        env_variables = {}
        if env_vars:
            env_variables = env_vars

        log_group = logs.LogGroup(
            self, f"{lambda_function_name}-lambda-log-group",
            retention=logs.RetentionDays.ONE_DAY,
            removal_policy = RemovalPolicy.DESTROY,
            log_group_name=f"/aws/lambda/{lambda_function_name}"
        )
        log_group.add_to_resource_policy(
            _iam.PolicyStatement(
                effect=_iam.Effect.ALLOW,
                principals=[_iam.ServicePrincipal("lambda.amazonaws.com")],
                actions=["logs:CreateLogStream", 
                         "logs:PutLogEvents",
                         ],
                resources=[f"arn:aws:logs:{Aws.REGION}:{Aws.ACCOUNT_ID}:log-group:/aws/lambda/{lambda_function_name}:*"],
            )
        )
        role = _iam.Role(self, f"{lambda_name}lambdarole",
            assumed_by=_iam.ServicePrincipal("lambda.amazonaws.com"),
            role_name=f"{lambda_name}lambdarole",
            managed_policies=[
                _iam.ManagedPolicy.from_aws_managed_policy_name(
                    "service-role/AWSLambdaBasicExecutionRole"),
                _iam.ManagedPolicy.from_aws_managed_policy_name(
                    "AmazonS3FullAccess")
            ],
        )
        role.add_to_policy(_iam.PolicyStatement(
                effect=_iam.Effect.ALLOW,
                actions=["sts:AssumeRole"],
                resources=["*"]
            ))
        role.add_to_policy(_iam.PolicyStatement(
                effect=_iam.Effect.ALLOW,
                actions=["sagemaker:InvokeEndpoint"],
                resources=["*"]
            ))
        role.add_to_policy(_iam.PolicyStatement(
                effect=_iam.Effect.ALLOW,
                actions=["comprehend:*"],
                resources=["*"]
            ))
        role.add_to_policy(_iam.PolicyStatement(
                effect=_iam.Effect.ALLOW,
                actions=["rekognition:*"],
                resources=["*"]
            ))
        role.add_to_policy(_iam.PolicyStatement(
                effect=_iam.Effect.ALLOW,
                actions=["cloudfront:*"],
                resources=["*"]
                ))
   
        
        self.lambda_function = _lambda.Function(self, f"{lambda_function_name}-function",
            runtime=_lambda.Runtime.PYTHON_3_10,
            handler="app.lambda_handler",
            code=_lambda.Code.from_asset(f"{code_path}"),
            role=role,
            function_name=f"{lambda_name}-function",
            timeout=Duration.seconds(60),
            log_group=log_group,
            memory_size=128,           
            environment=env_variables,
            layers=layers

        )
        if s3bucket:
            if s3access == "read":
                s3bucket.grant_read(self.lambda_function)
            elif s3access == "write":
                s3bucket.grant_write(self.lambda_function)
            
        