"""NewebPay API connector — AES-256-CBC encryption/decryption + Form POST."""

import hashlib
import json
from urllib.parse import urlencode, parse_qs

import requests
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

from auth.newebpay import get_ndnf_credentials, get_ndnp_credentials
from config.settings import get_url

REQUEST_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Content-Type": "application/x-www-form-urlencoded",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}


class NewebPayAPIError(Exception):
    """Custom exception for NewebPay API errors."""

    def __init__(self, status: str, message: str, endpoint: str = ""):
        self.status = status
        self.message = message
        self.endpoint = endpoint
        super().__init__(f"[{status}] {endpoint}: {message}")


def aes_encrypt(data: str, hash_key: str, hash_iv: str) -> str:
    """AES-256-CBC encrypt a string and return hex.

    Args:
        data: URL-encoded query string to encrypt.
        hash_key: 32-char AES key.
        hash_iv: 16-char AES IV.

    Returns:
        Hex-encoded encrypted string.
    """
    cipher = AES.new(
        hash_key.encode("utf-8"),
        AES.MODE_CBC,
        hash_iv.encode("utf-8"),
    )
    padded = pad(data.encode("utf-8"), AES.block_size)
    encrypted = cipher.encrypt(padded)
    return encrypted.hex()


def aes_decrypt(hex_data: str, hash_key: str, hash_iv: str) -> str:
    """AES-256-CBC decrypt a hex string.

    Args:
        hex_data: Hex-encoded encrypted string.
        hash_key: 32-char AES key.
        hash_iv: 16-char AES IV.

    Returns:
        Decrypted plaintext string.
    """
    cipher = AES.new(
        hash_key.encode("utf-8"),
        AES.MODE_CBC,
        hash_iv.encode("utf-8"),
    )
    raw = bytes.fromhex(hex_data)
    decrypted = unpad(cipher.decrypt(raw), AES.block_size)
    return decrypted.decode("utf-8")


def sha256_hash(aes_data: str, hash_key: str, hash_iv: str) -> str:
    """Generate SHA256 TradeSha for NDNF APIs.

    Format: HashKey={key}&{aes_data}&HashIV={iv} → SHA256 → uppercase hex.

    Args:
        aes_data: AES-encrypted hex string.
        hash_key: Hash Key.
        hash_iv: Hash IV.

    Returns:
        Uppercase SHA256 hex string.
    """
    raw = f"HashKey={hash_key}&{aes_data}&HashIV={hash_iv}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest().upper()


def check_value(params: dict, hash_key: str, hash_iv: str) -> str:
    """Generate CheckValue for Trade Query API (NPA-B02).

    Rules:
    1. Take Amt, MerchantID, MerchantOrderNo from params
    2. Sort alphabetically by key, join with &
    3. Prepend IV={hash_iv}&, append &Key={hash_key}
    4. SHA256 → uppercase

    Args:
        params: Dict containing Amt, MerchantID, MerchantOrderNo.
        hash_key: Hash Key.
        hash_iv: Hash IV.

    Returns:
        Uppercase SHA256 hex string.
    """
    check_fields = {
        "Amt": params["Amt"],
        "MerchantID": params["MerchantID"],
        "MerchantOrderNo": params["MerchantOrderNo"],
    }
    sorted_str = urlencode(sorted(check_fields.items()))
    raw = f"IV={hash_iv}&{sorted_str}&Key={hash_key}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest().upper()


def parse_response(text: str, hash_key: str, hash_iv: str, encrypted_key: str = "TradeInfo") -> dict:
    """Parse and decrypt a NewebPay API response.

    Args:
        text: Raw response text (URL-encoded or JSON).
        hash_key: Hash Key for decryption.
        hash_iv: Hash IV for decryption.
        encrypted_key: The key containing encrypted data (TradeInfo or Period).

    Returns:
        Parsed response dict with decrypted Result.
    """
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        data = {k: v[0] for k, v in parse_qs(text).items()}

    if encrypted_key in data and data[encrypted_key]:
        decrypted = aes_decrypt(data[encrypted_key], hash_key, hash_iv)
        try:
            data["DecryptedData"] = json.loads(decrypted)
        except json.JSONDecodeError:
            data["DecryptedData"] = dict(
                item.split("=", 1) for item in decrypted.split("&") if "=" in item
            )

    return data


def newebpay_form_ndnf(endpoint_key: str, trade_params: dict, version: str = "2.0") -> dict:
    """Generate encrypted form data for an NDNF frontend redirect API (no POST).

    Returns the form action URL and all fields needed to construct an HTML form
    that redirects the user to NewebPay's payment page.

    Args:
        endpoint_key: Key from ENDPOINTS dict.
        trade_params: Trade parameters to encrypt into TradeInfo.
        version: API version string.

    Returns:
        Dict with 'url' and 'form_data' containing MerchantID, TradeInfo, TradeSha, Version.
    """
    merchant_id, hash_key, hash_iv = get_ndnf_credentials()
    trade_params["MerchantID"] = merchant_id

    query_string = urlencode(trade_params)
    trade_info = aes_encrypt(query_string, hash_key, hash_iv)
    trade_sha = sha256_hash(trade_info, hash_key, hash_iv)

    return {
        "url": get_url(endpoint_key),
        "form_data": {
            "MerchantID": merchant_id,
            "TradeInfo": trade_info,
            "TradeSha": trade_sha,
            "Version": version,
        },
    }


def newebpay_form_ndnp(endpoint_key: str, post_params: dict) -> dict:
    """Generate encrypted form data for an NDNP frontend redirect API (no POST).

    Returns the form action URL and all fields needed to construct an HTML form
    that redirects the user to NewebPay's periodic payment page.

    Args:
        endpoint_key: Key from ENDPOINTS dict.
        post_params: Parameters to encrypt into PostData_.

    Returns:
        Dict with 'url' and 'form_data' containing MerchantID_, PostData_.
    """
    merchant_id, hash_key, hash_iv = get_ndnp_credentials()

    query_string = urlencode(post_params)
    post_data = aes_encrypt(query_string, hash_key, hash_iv)

    return {
        "url": get_url(endpoint_key),
        "form_data": {
            "MerchantID_": merchant_id,
            "PostData_": post_data,
        },
    }


def newebpay_post_ndnf(endpoint_key: str, trade_params: dict) -> dict:
    """POST to an NDNF backend API (cancel, close/refund, e-wallet refund).

    Payload format: MerchantID_, PostData_ (AES only, same as NDNP).
    Uses NDNF credentials.

    Args:
        endpoint_key: Key from ENDPOINTS dict.
        trade_params: Trade parameters to encrypt.

    Returns:
        Parsed response dict.
    """
    merchant_id, hash_key, hash_iv = get_ndnf_credentials()

    query_string = urlencode(trade_params)
    post_data = aes_encrypt(query_string, hash_key, hash_iv)

    url = get_url(endpoint_key)
    form_data = {
        "MerchantID_": merchant_id,
        "PostData_": post_data,
    }

    response = requests.post(url, data=form_data, headers=REQUEST_HEADERS, timeout=60)

    if response.status_code >= 400:
        raise NewebPayAPIError(
            status=str(response.status_code),
            message=response.text[:500],
            endpoint=endpoint_key,
        )

    try:
        return response.json()
    except json.JSONDecodeError:
        return {"raw": response.text}


def newebpay_post_ndnp(endpoint_key: str, post_params: dict) -> dict:
    """POST to an NDNP (recurring payment) API.

    Payload format: MerchantID_, PostData_ (AES only, no SHA).

    Args:
        endpoint_key: Key from ENDPOINTS dict.
        post_params: Parameters to encrypt.

    Returns:
        Parsed and decrypted response dict.
    """
    merchant_id, hash_key, hash_iv = get_ndnp_credentials()

    query_string = urlencode(post_params)
    post_data = aes_encrypt(query_string, hash_key, hash_iv)

    url = get_url(endpoint_key)
    form_data = {
        "MerchantID_": merchant_id,
        "PostData_": post_data,
    }

    response = requests.post(url, data=form_data, headers=REQUEST_HEADERS, timeout=60)

    if response.status_code >= 400:
        raise NewebPayAPIError(
            status=str(response.status_code),
            message=response.text[:500],
            endpoint=endpoint_key,
        )

    try:
        data = response.json()
    except json.JSONDecodeError:
        data = {"raw": response.text}

    # Decrypt the "period" field if present
    if "period" in data and data["period"]:
        try:
            decrypted = aes_decrypt(data["period"], hash_key, hash_iv)
            try:
                data["DecryptedData"] = json.loads(decrypted)
            except json.JSONDecodeError:
                data["DecryptedData"] = dict(
                    item.split("=", 1) for item in decrypted.split("&") if "=" in item
                )
        except (ValueError, Exception):
            data["DecryptedData"] = {"raw_period": data["period"]}

    return data.get("DecryptedData", data)


def newebpay_query(trade_params: dict, version: str = "2.0") -> dict:
    """POST to Trade Query API (NPA-B02) — uses CheckValue instead of AES.

    Args:
        trade_params: Must contain MerchantOrderNo and Amt.
        version: API version string.

    Returns:
        Parsed and decrypted response dict.
    """
    merchant_id, hash_key, hash_iv = get_ndnf_credentials()

    params = {
        "MerchantID": merchant_id,
        "Version": version,
        "RespondType": "JSON",
        "TimeStamp": str(int(__import__("time").time())),
        "MerchantOrderNo": trade_params["MerchantOrderNo"],
        "Amt": trade_params["Amt"],
    }
    params["CheckValue"] = check_value(params, hash_key, hash_iv)

    url = get_url("trade_query")
    response = requests.post(url, data=params, headers=REQUEST_HEADERS, timeout=60)

    if response.status_code >= 400:
        raise NewebPayAPIError(
            status=str(response.status_code),
            message=response.text[:500],
            endpoint="trade_query",
        )

    try:
        data = response.json()
    except json.JSONDecodeError:
        data = {"raw": response.text}

    return data
