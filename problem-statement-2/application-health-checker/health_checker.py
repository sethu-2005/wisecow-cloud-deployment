
import urllib.request
import urllib.error
import logging
import argparse

logging.basicConfig(
    filename="logs/application_health.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def check_application(url, timeout):

    print("\n========== APPLICATION HEALTH CHECK ==========")
    print(f"Application URL: {url}")

    try:
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "Python-Health-Checker"}
        )

        with urllib.request.urlopen(request, timeout=timeout) as response:
            status = response.status

        if 200 <= status < 400:
            message = f"UP - Application is responding. HTTP Status: {status}"
            print(message)
            logging.info(message)
        else:
            message = f"DOWN - Application returned HTTP Status: {status}"
            print(message)
            logging.error(message)

    except urllib.error.HTTPError as error:
        message = f"DOWN - HTTP Error: {error.code}"
        print(message)
        logging.error(message)

    except (urllib.error.URLError, TimeoutError, OSError) as error:
        message = f"DOWN - Application unavailable: {error}"
        print(message)
        logging.error(message)

    print("==============================================")

if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Application HTTP Health Checker"
    )

    parser.add_argument("url", help="Application URL to check")
    parser.add_argument(
        "--timeout",
        type=int,
        default=5,
        help="Request timeout in seconds"
    )

    args = parser.parse_args()

    check_application(args.url, args.timeout)
