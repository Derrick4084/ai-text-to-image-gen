from aws_cdk import (
    aws_s3 as _s3,
    aws_cloudfront as _cf,
    aws_cloudfront_origins as _origins,
    aws_s3_deployment as _s3deploy, 
    Aws,
    RemovalPolicy,
    Stack,
    CfnOutput
)
from constructs import Construct

class CloudfrontStack(Stack):

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # create bucket for web pages
        static_web_bucket = _s3.Bucket(self, "genai-website-bucket",
            bucket_name=f"imageai-website-{Aws.ACCOUNT_ID}",
            removal_policy=RemovalPolicy.DESTROY,
            auto_delete_objects=True
        )
        
        # deploys web pages to bucket
        web_deploy = _s3deploy.BucketDeployment(self, "Deployment",
            sources=[_s3deploy.Source.asset("./web")],
            destination_bucket=static_web_bucket
        )
        web_deploy.node.add_dependency(static_web_bucket)

        # create bucket for cloudfront logs
        cf_log_bucket = _s3.Bucket(
            self,
            "cloudfront-log-bucket",
            bucket_name=f"genai-cloudfront-logs-{Aws.ACCOUNT_ID}",
            encryption=_s3.BucketEncryption.S3_MANAGED,
            removal_policy=RemovalPolicy.DESTROY,
            block_public_access=_s3.BlockPublicAccess.BLOCK_ALL,
            enforce_ssl=True,
            auto_delete_objects=True,
            access_control=_s3.BucketAccessControl.LOG_DELIVERY_WRITE
        )

        # create cloudfront distribution
        cf_distribution = _cf.Distribution(self, "Distribution",
            default_behavior=_cf.BehaviorOptions(
                origin=_origins.S3BucketOrigin.with_origin_access_control(
                    static_web_bucket,
                    origin_access_levels=[_cf.AccessLevel.READ]
                ),
                allowed_methods=_cf.AllowedMethods.ALLOW_ALL,
                viewer_protocol_policy=_cf.ViewerProtocolPolicy.REDIRECT_TO_HTTPS,
                cache_policy=_cf.CachePolicy.CACHING_OPTIMIZED,
            ),
            default_root_object="index.html",
            http_version=_cf.HttpVersion.HTTP2_AND_3,
            minimum_protocol_version=_cf.SecurityPolicyProtocol.TLS_V1_2_2021,
            enable_logging=True,
            log_bucket=cf_log_bucket,
            error_responses=[
                _cf.ErrorResponse(
                    http_status=404,
                    response_page_path="/index.html"
                )
            ]
        )

        CfnOutput(self, "CloudFrontURL", 
            value=f"https://{cf_distribution.distribution_domain_name}",
            export_name="CloudFrontURL")
        
        CfnOutput(self, "Webbucket",
            value=static_web_bucket.bucket_name,
            export_name="StaticWebBucket")
