"""googletrans 4.0.x를 예전처럼 쉽게(동기 방식으로) 쓰게 해 주는 작은 도우미입니다.

    from easy_translator import Translator
    translator = Translator()
    result1 = translator.translate("행복하세요", dest='en', src='auto')
    print(result1.text)

googletrans 4.0부터 translate()가 비동기(async) 함수로 바뀌어서
예전 코드 그대로 쓰면 'coroutine' object has no attribute 'text' 오류가 납니다.
이 파일이 그 차이를 대신 처리하고, 문제가 생기면 한국어로 알려 줍니다.
"""
import asyncio
import concurrent.futures
import inspect
import os
import sys
import traceback
import types


def _stop(*messages):
    # 학생이 읽기 쉬운 짧은 안내만 보여 주고 프로그램을 끝냅니다 (긴 오류 메시지 없이)
    for line in messages:
        print(line, file=sys.stderr)
    raise SystemExit(1)


try:
    from googletrans import Translator as _AsyncTranslator
    import httpx
except ImportError as e:
    if getattr(e, "name", None) == "googletrans":
        _stop("googletrans가 설치되어 있지 않습니다.",
              "터미널에서 다음 명령을 실행한 뒤 다시 해 보세요:  pip install googletrans==4.0.2")
    _stop("설치된 googletrans(또는 함께 쓰는 패키지)가 이 예제와 맞지 않습니다.",
          "터미널에서 다음 명령을 실행한 뒤 다시 해 보세요:  pip install googletrans==4.0.2")

# 3.0.0, 4.0.0rc1 같은 예전 버전은 translate()가 async가 아니고 요즘 파이썬에서 잘 동작하지 않습니다
if not inspect.iscoroutinefunction(_AsyncTranslator.translate):
    _stop("설치된 googletrans 버전이 이 예제와 맞지 않습니다 (4.0.2가 필요합니다).",
          "터미널에서 다음 명령을 실행한 뒤 다시 해 보세요:  pip install googletrans==4.0.2")

_GOOGLETRANS_DIR = os.path.dirname(inspect.getfile(_AsyncTranslator))


class Translator:
    """googletrans.Translator()처럼 쓰는 번역기. translate()는 .text가 있는 결과를 돌려줍니다."""

    def translate(self, text, dest='en', src='auto'):
        # 빈 줄은 번역할 것이 없으므로 구글에 보내지 않고 빈 결과를 돌려줍니다
        if isinstance(text, str) and not text.strip():
            return types.SimpleNamespace(text="", src=src, dest=dest, origin=text, pronunciation="", extra_data=None)

        async def _job():
            # 호출할 때마다 새로 열고 닫습니다 (한 번 연 연결은 다음 asyncio.run()에서 쓸 수 없음)
            async with _AsyncTranslator(raise_exception=True) as t:
                return await t.translate(text, dest=dest, src=src)

        try:
            return _run(_job())
        except httpx.TimeoutException:
            _stop("번역 서버가 응답하지 않습니다. 인터넷 연결을 확인하고 잠시 후 다시 실행해 주세요.")
        except httpx.HTTPError:
            _stop("번역 서버에 연결하지 못했습니다. 인터넷 연결을 확인한 뒤 다시 실행해 주세요.")
        except ValueError as e:
            if "language" in str(e):
                _stop(f"언어 코드가 올바르지 않습니다 (dest='{dest}', src='{src}').",
                      "main9-2.py를 실행해 쓸 수 있는 언어 코드를 확인해 주세요. 예: 한국어 'ko', 영어 'en'")
            _stop("번역 결과를 읽지 못했습니다. 구글 번역의 응답 형식이 바뀌었을 수 있습니다.")
        except Exception as e:
            code = str(e).split('"')[1] if 'Unexpected status code "' in str(e) else None
            if code in ("302", "403", "429", "503"):
                _stop(f"구글 번역이 지금 요청을 잠시 막고 있습니다 (상태 코드 {code}).",
                      "요청이 너무 많았을 수 있습니다. 몇 분(길면 몇 시간) 기다린 뒤 다시 실행해 주세요.")
            if code:
                _stop(f"번역 서버가 예상하지 못한 응답을 보냈습니다 (상태 코드 {code}). 잠시 후 다시 실행해 주세요.")
            # 문장을 제대로 넣었는데 googletrans 안에서 난 오류일 때만 버전 안내를 붙입니다
            in_googletrans = any(fr.filename.startswith(_GOOGLETRANS_DIR)
                                 for fr in traceback.extract_tb(e.__traceback__))
            if isinstance(text, (str, list)) and in_googletrans:
                _stop(f"번역 중 알 수 없는 오류가 났습니다: {type(e).__name__}: {e}",
                      "googletrans 버전을 확인해 주세요:  pip install googletrans==4.0.2")
            _stop(f"알 수 없는 오류: {type(e).__name__}: {e}")


def _run(coro):
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coro)  # 보통의 .py 실행
    # 주피터·코랩처럼 이미 이벤트 루프가 돌고 있으면 따로 스레드에서 실행합니다
    with concurrent.futures.ThreadPoolExecutor(1) as pool:
        return pool.submit(asyncio.run, coro).result()
