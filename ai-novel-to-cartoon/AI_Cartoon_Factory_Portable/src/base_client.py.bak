"""
基础API客户端类
"""

import requests
import json
import time
import hashlib
import hmac
from typing import Dict, Any, Optional
from datetime import datetime
import logging

from config import config

logger = logging.getLogger(__name__)

class BaseAPIClient:
    """基础API客户端"""
    
    def __init__(self, service_name: str = "ml_maas"):
        self.access_key = config.VOLC_ACCESS_KEY
        self.secret_key = config.VOLC_SECRET_KEY
        self.service_name = service_name
        self.region = "cn-beijing"
        self.timeout = 30
    
    def _generate_signature(self, method: str, path: str, body: str = "") -> Dict[str, str]:
        """
        生成火山引擎API签名
        
        Args:
            method: HTTP方法
            path: 请求路径
            body: 请求体
            
        Returns:
            包含签名头的字典
        """
        # 当前时间
        now = datetime.utcnow()
        amz_date = now.strftime('%Y%m%dT%H%M%SZ')
        date_stamp = now.strftime('%Y%m%d')
        
        # 1. 创建规范请求
        canonical_uri = path
        canonical_querystring = ""
        
        # 请求头
        canonical_headers = f"content-type:application/json\nhost:ark.cn-beijing.volces.com\nx-date:{amz_date}\n"
        signed_headers = "content-type;host;x-date"
        
        # 请求体哈希
        if body:
            payload_hash = hashlib.sha256(body.encode('utf-8')).hexdigest()
        else:
            payload_hash = hashlib.sha256(b"").hexdigest()
        
        canonical_request = f"{method}\n{canonical_uri}\n{canonical_querystring}\n{canonical_headers}\n{signed_headers}\n{payload_hash}"
        
        # 2. 创建签名字符串
        algorithm = "HMAC-SHA256"
        credential_scope = f"{date_stamp}/{self.region}/{self.service_name}/request"
        string_to_sign = f"{algorithm}\n{amz_date}\n{credential_scope}\n{hashlib.sha256(canonical_request.encode('utf-8')).hexdigest()}"
        
        # 3. 计算签名
        def sign(key, msg):
            return hmac.new(key, msg.encode('utf-8'), hashlib.sha256).digest()
        
        k_date = sign((f"HMA4{self.secret_key}").encode('utf-8'), date_stamp)
        k_region = sign(k_date, self.region)
        k_service = sign(k_region, self.service_name)
        k_signing = sign(k_service, "request")
        signature = hmac.new(k_signing, string_to_sign.encode('utf-8'), hashlib.sha256).hexdigest()
        
        # 4. 构造授权头
        authorization_header = f"{algorithm} Credential={self.access_key}/{credential_scope}, SignedHeaders={signed_headers}, Signature={signature}"
        
        return {
            "Content-Type": "application/json",
            "Host": "ark.cn-beijing.volces.com",
            "X-Date": amz_date,
            "Authorization": authorization_header
        }
    
    def _make_request(self, method: str, url: str, data: Optional[Dict] = None, 
                     headers: Optional[Dict] = None, retry_count: int = 3) -> Optional[requests.Response]:
        """
        发送HTTP请求
        
        Args:
            method: HTTP方法
            url: 请求URL
            data: 请求数据
            headers: 请求头
            retry_count: 重试次数
            
        Returns:
            响应对象
        """
        for attempt in range(retry_count):
            try:
                request_headers = headers or {}
                
                # 准备请求体
                json_data = None
                if data is not None:
                    json_data = json.dumps(data, ensure_ascii=False)
                
                # 发送请求
                start_time = time.time()
                
                if method.upper() == "GET":
                    response = requests.get(url, headers=request_headers, timeout=self.timeout)
                elif method.upper() == "POST":
                    response = requests.post(url, headers=request_headers, json=data, timeout=self.timeout)
                elif method.upper() == "PUT":
                    response = requests.put(url, headers=request_headers, json=data, timeout=self.timeout)
                elif method.upper() == "DELETE":
                    response = requests.delete(url, headers=request_headers, timeout=self.timeout)
                else:
                    raise ValueError(f"不支持的HTTP方法: {method}")
                
                elapsed_time = time.time() - start_time
                logger.info(f"{method} {url} 响应时间: {elapsed_time:.2f}秒")
                
                # 记录请求日志
                if config.DEBUG_MODE:
                    logger.debug(f"请求 {method} {url} - 状态码: {response.status_code} - 耗时: {elapsed_time:.2f}s")
                
                return response
                
            except requests.exceptions.Timeout:
                logger.warning(f"请求超时，尝试 {attempt + 1}/{retry_count}")
                if attempt == retry_count - 1:
                    logger.error("请求超时，重试次数用尽")
                    raise
                time.sleep(2 ** attempt)  # 指数退避
                
            except requests.exceptions.ConnectionError:
                logger.warning(f"连接错误，尝试 {attempt + 1}/{retry_count}")
                if attempt == retry_count - 1:
                    logger.error("连接错误，重试次数用尽")
                    raise
                time.sleep(2 ** attempt)
                
            except Exception as e:
                logger.error(f"请求异常: {e}")
                if attempt == retry_count - 1:
                    raise
                time.sleep(2 ** attempt)
        
        return None
    
    def _handle_response(self, response: requests.Response, parse_json: bool = True) -> Any:
        """
        处理响应
        
        Args:
            response: 响应对象
            parse_json: 是否解析为JSON
            
        Returns:
            处理后的数据
        """
        try:
            if response.status_code >= 400:
                error_msg = f"API错误: {response.status_code} - {response.text}"
                logger.error(error_msg)
                raise Exception(error_msg)
            
            if parse_json:
                return response.json()
            else:
                return response.text
                
        except json.JSONDecodeError as e:
            logger.error(f"JSON解析失败: {e} - 响应: {response.text[:200]}")
            raise
        except Exception as e:
            logger.error(f"处理响应失败: {e}")
            raise
    
    def test_connection(self) -> bool:
        """测试API连接"""
        try:
            # 使用一个简单的请求测试连接
            test_url = "https://ark.cn-beijing.volces.com/api/v3/health"
            response = self._make_request("GET", test_url)
            
            if response and response.status_code == 200:
                logger.info("API连接测试成功")
                return True
            else:
                logger.warning("API连接测试失败")
                return False
                
        except Exception as e:
            logger.error(f"API连接测试异常: {e}")
            return False
    
    def get(self, url: str, headers: Optional[Dict] = None) -> Optional[Dict]:
        """
        发送GET请求
        
        Args:
            url: 请求URL
            headers: 请求头
            
        Returns:
            响应数据
        """
        response = self._make_request("GET", url, headers=headers)
        if response:
            try:
                return self._handle_response(response)
            except Exception:
                logger.error("响应处理失败")
        return None
    
    def post(self, url: str, data: Dict, headers: Optional[Dict] = None) -> Optional[Dict]:
        """
        发送POST请求
        
        Args:
            url: 请求URL
            data: 请求数据
            headers: 请求头
            
        Returns:
            响应数据
        """
        response = self._make_request("POST", url, data=data, headers=headers)
        if response:
            try:
                return self._handle_response(response)
            except Exception:
                logger.error("响应处理失败")
        return None

class VolcEngineClient(BaseAPIClient):
    """火山引擎API客户端"""
    
    def __init__(self):
        super().__init__(service_name="ml_maas")
        self.base_url = "https://ark.cn-beijing.volces.com/api/v3"
    
    def text_to_image(self, prompt: str, model: str = None) -> Optional[Dict]:
        """
        文生图
        
        Args:
            prompt: 提示词
            model: 模型名称
            
        Returns:
            响应数据
        """
        model = model or "doubao-v1.5-t2i"
        endpoint = "/text2image"
        url = f"{self.base_url}{endpoint}"
        
        data = {
            "model": model,
            "prompt": prompt,
            "size": f"{config.VIDEO_WIDTH}x{config.VIDEO_HEIGHT}",
            "n": 1
        }
        
        # 生成签名
        body = json.dumps(data, ensure_ascii=False)
        headers = self._generate_signature("POST", endpoint, body)
        
        return self.post(url, data, headers)
    
    def image_to_video(self, image_url: str, model: str = None) -> Optional[Dict]:
        """
        图生视频
        
        Args:
            image_url: 图片URL
            model: 模型名称
            
        Returns:
            响应数据
        """
        model = model or "doubao-seedance-1-0-pro-250528"
        endpoint = "/image2video"
        url = f"{self.base_url}{endpoint}"
        
        data = {
            "model": model,
            "image_url": image_url,
            "duration": config.DURATION_PER_CHAPTER * 60  # 转换为秒
        }
        
        # 生成签名
        body = json.dumps(data, ensure_ascii=False)
        headers = self._generate_signature("POST", endpoint, body)
        
        return self.post(url, data, headers)

# 全局客户端实例
volc_client = VolcEngineClient()
