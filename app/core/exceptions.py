"""
로또 애플리케이션 예외 클래스
"""


class LottoAPIException(Exception):
    """로또 API 관련 기본 예외"""
    pass


class NetworkError(LottoAPIException):
    """네트워크 오류"""
    pass


class DrawNotFoundError(LottoAPIException):
    """회차를 찾을 수 없음"""
    pass


class InvalidResponseError(LottoAPIException):
    """잘못된 API 응답"""
    pass


class DataFileError(LottoAPIException):
    """파일 입출력 오류"""
    pass
