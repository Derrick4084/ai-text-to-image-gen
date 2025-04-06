from aws_cdk import (
    aws_s3 as _s3,
    aws_cloudfront as _cf,
    aws_cloudfront_origins as _origins,
    aws_s3_deployment as _s3deploy, 
    Duration,
    Aws,
    RemovalPolicy,
    Stack,
    CfnOutput
)
from constructs import Construct

class CloudfrontStack(Stack):

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        
        origin_access_identity = _cf.OriginAccessIdentity(self, "OAI",
            comment="OAI for static web bucket"
        )

        static_web_bucket = _s3.Bucket(self, "genai-website-bucket",
            bucket_name=f"imageai-website-{Aws.ACCOUNT_ID}",
            removal_policy=RemovalPolicy.DESTROY,
            auto_delete_objects=True
        )
        static_web_bucket.grant_read(origin_access_identity)

        
        web_deploy = _s3deploy.BucketDeployment(self, "Deployment",
            sources=[_s3deploy.Source.asset("./web")],
            destination_bucket=static_web_bucket
        )
        web_deploy.node.add_dependency(static_web_bucket)

        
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


        cf_distribution = _cf.Distribution(self, "Distribution",
            default_behavior=_cf.BehaviorOptions(
                origin=_origins.S3Origin(
                    static_web_bucket,
                    origin_access_identity=origin_access_identity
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

        

        # cf_distribution = _cf.Distribution(
        #     default_root_object="index.html",
        #     default_behavior=_cf.BehaviorOptions(
        #         allowed_methods=_cf.AllowedMethods.ALLOW_ALL,
        #         origin=_cf.OriginBase(
        #             origin_path="/"
        #         ),
        #         viewer_protocol_policy=_cf.ViewerProtocolPolicy.REDIRECT_TO_HTTPS,
        #         origin_request_policy=_cf.OriginRequestPolicy.CORS_S3_ORIGIN,
        #         cache_policy=_cf.CachePolicy.CACHING_OPTIMIZED,
        #         origin_access_identity=origin_access_identity,
        #         response_headers_policy=_cf.ResponseHeadersPolicy.CORS_ALLOW_ALL_ORIGINS_WITH_PREFLIGHT_AND_SECURITY_HEADERS

        #     ),
        #     enable_logging=True,
        #     log_bucket=cf_log_bucket,
        #     error_responses=[
        #         _cf.ErrorResponse(
        #             http_status=404
        #         )
        #     ]
            

        # )

        
        # cf_distribution = _cf.CloudFrontWebDistribution(self, "imagegen-website-distribution",
        #     origin_configs=[ _cf.SourceConfiguration(
        #         s3_origin_source=_cf.S3OriginConfig(
        #             s3_bucket_source=static_web_bucket,
        #             origin_access_identity=origin_access_identity
        #         ),           
        #         behaviors=[_cf.Behavior(                    
        #             compress=False,
        #             is_default_behavior=True,
        #             allowed_methods=_cf.CloudFrontAllowedMethods.ALL,
        #             cached_methods=_cf.CloudFrontAllowedCachedMethods.GET_HEAD_OPTIONS,
        #             default_ttl=Duration.seconds(86400),
        #             min_ttl=Duration.seconds(300),
        #             max_ttl=Duration.seconds(31536000),
        #             viewer_protocol_policy=_cf.ViewerProtocolPolicy.REDIRECT_TO_HTTPS
        #             )                    
        #         ]
        #     )                
        #     ],
        #     logging_config=_cf.LoggingConfiguration(
        #         bucket=cf_log_bucket,
        #         include_cookies=False
        #     ),
        #     default_root_object="index.html",
        #     enabled=True,
        #     error_configurations=[
        #         _cf.CfnDistribution.CustomErrorResponseProperty(
        #             error_code=403,
        #             error_caching_min_ttl=10
        #         )
        #     ],
        #     http_version=_cf.HttpVersion.HTTP2,
        # )

        CfnOutput(self, "CloudFrontURL", 
            value=f"https://{cf_distribution.distribution_domain_name}",
            export_name="CloudFrontURL")
        
        CfnOutput(self, "Webbucket",
            value=static_web_bucket.bucket_name,
            export_name="StaticWebBucket")
