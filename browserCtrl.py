from PyQt5.QtCore import pyqtSignal, QThread
from selenium import webdriver
import json
import os
import platform
import time
import random
import pyperclip
import subprocess
from selenium.common.exceptions import WebDriverException
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from subprocess import CREATE_NO_WINDOW
import chromedriver_autoinstaller
from appLog import log


try:
    log.info("browserCTRL start to dl")
    chromedriver_autoinstaller.install()
except:
    log.exception("")
CHROME = 1
FIREFOX = 2


class Web(QThread):
    __URL = 'https://web.whatsapp.com/'
    driverNum = 0
    lcdNumber_reviewed = pyqtSignal(int)
    lcdNumber_nwa = pyqtSignal(int)
    lcdNumber_wa = pyqtSignal(int)
    LogBox = pyqtSignal(str)
    wa = pyqtSignal(str)
    nwa = pyqtSignal(str)
    EndWork = pyqtSignal(str)

    def __init__(self, parent=None, counter_start=0, step='A', numList=None, sleepMin=3, sleepMax=6, text='', path='',
                 Remember=False, browser=1):
        super(Web, self).__init__(parent)
        self.counter_start = counter_start
        self.Numbers = numList
        self.step = step
        self.sleepMin = sleepMin
        self.sleepMax = sleepMax
        self.text = text
        self.path = path
        self.remember = Remember
        self.isRunning = True
        try:
            if not os.path.exists('./temp/cache'):
                os.makedirs('temp/cache/')
        except:
            os.makedirs('./temp/cache/')
        # Save Session Section
        self.__platform = platform.system().lower()
        if self.__platform != 'windows' and self.__platform != 'linux':
            raise OSError('Only Windows and Linux are supported for now.')

        self.__browser_choice = 0
        self.__browser_options = None
        self.__browser_user_dir = None
        self.__driver = None
        self.service = Service()
        self.service.creation_flags = CREATE_NO_WINDOW
        if browser == 1:
            self.set_browser(CHROME)
        elif browser == 2:
            self.set_browser(FIREFOX)

        self.__init_browser()

    def driverBk(self):
        option = webdriver.ChromeOptions()
        option.add_argument("--disable-notifications")
        # Persistent profile (cookies) when remember flag enabled
        try:
            if self.remember:
                profile_path = os.path.abspath('temp/chrome_profile')
                if not os.path.exists(profile_path):
                    os.makedirs(profile_path, exist_ok=True)
                option.add_argument(fr"--user-data-dir={profile_path}")
                option.add_argument("--profile-directory=Default")
        except Exception:
            log.exception("Persistent profile setup failed")
        try:
            try:
                self.__driver = webdriver.Chrome(options=option, service=self.service)
                log.debug("webDriver")
            except:
                log.exception("error remeber")
                self.__driver = webdriver.Chrome(service=self.service)
        except:
            log.exception("Chrome ->:")
            # if not os.path.exists('temp/F.Options'):
            #     os.mkdir('temp/F.Options')
            # optionsF = webdriver.FirefoxOptions()
            # optionsF.add_argument('-headless')  ## hidden Browser
            try:
                self.__driver = webdriver.Firefox()
            except:
                pass
        try:
            self.__driver.set_window_position(0, 0)
            self.__driver.set_window_size(1080, 840)
        except:
            pass

    def is_logged_in(self):
        status = self.__driver.execute_script(
            "if (document.querySelector('*[data-icon=new-chat-outline]') !== null) { return true } else { return false }"
        )
        return status

    def copyToClipboard(self, text):
        try:  # Copy Text To clipboard
            try:
                subprocess.run("pbcopy", universal_newlines=True, input=text)
            except Exception:
                pyperclip.copy(text)
        except Exception:
            subprocess.run("pbcopy", universal_newlines=True, input=text)
        finally:
            pyperclip.copy(text)

    def ANALYZ(self):
        try:
            log.debug("analyz")
            if self.remember:
                log.debug("remember")
                cacheList = []
                try:
                    cacheList = os.listdir('temp/cache/')
                except Exception:
                    pass
                if 'last_session.json' in cacheList:
                    self.access_by_file("./temp/cache/last_session.json")
                    log.debug('recover:last_session')
                elif len(cacheList) != 0:
                    self.access_by_file(f"./temp/cache/{cacheList[0]}")
                    log.debug('recover:first_file')
                else:
                    self.driverBk()
                    self.__driver.get(self.__URL)
            else:
                log.debug("! remember !")
                self.driverBk()
                self.__driver.get(self.__URL)

            while True:
                log.debug("Login Check")
                time.sleep(1)
                if self.is_logged_in():
                    log.debug("login")
                    logtxt = "Login Success"
                    self.LogBox.emit(logtxt)
                    # Save session once after successful login if persistence desired
                    try:
                        if self.remember:
                            self._persist_session_once()
                    except Exception:
                        log.exception("Persist session (ANALYZ)")
                    break
            log.debug("thread:", self.counter_start)
            i = 0
            f = 0
            nf = 0
            for num in self.Numbers:
                logtxt = ""
                try:
                    time.sleep(3)
                    if i == 0:
                        execu = f"""
                                var a = document.createElement('a');
                                var link = document.createTextNode("hiding");
                                a.appendChild(link);
                                a.href = "https://wa.me/{num}";
                                document.head.appendChild(a);
                                """
                        try:
                            self.__driver.execute_script(execu)
                        except:
                            log.exception("error")
                    else:
                        element = self.__driver.find_element(By.XPATH, '/html/head/a')
                        self.__driver.execute_script(f"arguments[0].setAttribute('href','https://wa.me/{num}');",
                                                     element)
                    user = self.__driver.find_element(By.XPATH, '/html/head/a')
                    self.__driver.execute_script("arguments[0].click();", user)
                    time.sleep(2)
                    sourceWeb = self.__driver.page_source
                    if "Phone number shared via url is invalid" in sourceWeb:
                        log.debug(f"Not Found {num}")
                        nf += 1
                        self.lcdNumber_nwa.emit(nf)
                        logtxt = f"Number::{num} => Not Find!"
                        self.nwa.emit(f"{num}")
                    else:
                        log.debug("find", num)
                        f += 1
                        self.lcdNumber_wa.emit(f)
                        logtxt = f"Number::{num} => Find."
                        self.wa.emit(f"{num}")
                except:
                    logtxt = f"Number::{num} Error !"
                    continue
                finally:
                    i += 1
                    log.debug(i)
                    self.lcdNumber_reviewed.emit(i)
                    self.LogBox.emit(logtxt)
            time.sleep(2)
            log.debug("end")
            self.EndWork.emit("-- analysis completed --")
            self.isRunning = False
            self.__driver.quit()
        except:
            log.exception("Analyz ->:")

    def SendTEXT(self):
        log.debug("sent text")
        if self.remember:
            try:
                cacheList = os.listdir('temp/cache/')
            except Exception:
                cacheList = []
            if 'last_session.json' in cacheList:
                self.access_by_file("./temp/cache/last_session.json")
                log.debug('recover:last_session')
            elif len(cacheList) != 0:
                self.access_by_file(f"./temp/cache/{cacheList[0]}")
                log.debug('recover:first_file')
            else:
                self.driverBk()
                self.__driver.get(self.__URL)
        else:
            self.driverBk()
            self.__driver.get(self.__URL)
        time.sleep(2)
        while True:
            time.sleep(1)
            if self.is_logged_in():
                log.debug("login")
                logtxt = "Login Success"
                self.LogBox.emit(logtxt)
                try:
                    if self.remember:
                        self._persist_session_once()
                except Exception:
                    log.exception("Persist session (TEXT)")
                break
        i = 0
        f = 0
        nf = 0
        from random import randint
        log.debug(self.Numbers)
        for num in self.Numbers:
            logtxt = ""
            try:
                # Direct navigation (simpler & more reliable)
                self.__driver.get(f"https://web.whatsapp.com/send?phone={num}&text=&type=phone_number&app_absent=0")
                # Try Python heuristic first
                found_box = self._find_compose_box(timeout=5)
                # Fallback to JS-driven detection if not found
                if not found_box:
                    found_box = self._find_compose_box_js(timeout=8)
                if not found_box:
                    # Determine invalid vs not loaded
                    source_sample = self.__driver.page_source[:600]
                    if "invalid" in source_sample.lower() or "incorrect" in source_sample.lower():
                        nf += 1
                        self.lcdNumber_nwa.emit(nf)
                        logtxt = f"Number::{num} => No Send! (invalid)"
                        self.nwa.emit(f"{num}")
                    else:
                        logtxt = f"Error To Number = {num} (no compose box)"
                    continue
                # Compose box present => send text
                try:
                    self.__driver.execute_script("arguments[0].focus();", found_box)
                except Exception:
                    pass
                self.copyToClipboard(self.text)
                try:
                    found_box.send_keys(Keys.CONTROL, 'v')
                except Exception:
                    # fallback: direct text injection
                    try:
                        found_box.send_keys(self.text)
                    except Exception:
                        logtxt = f"Error To Number = {num} (input send failed)"
                        continue
                time.sleep(0.5)
                try:
                    found_box.send_keys(Keys.RETURN)
                except Exception:
                    try:
                        found_box.send_keys(Keys.ENTER)
                    except Exception:
                        logtxt = f"Error To Number = {num} (enter failed)"
                        continue
                f += 1
                self.lcdNumber_wa.emit(f)
                logtxt = f"Number::{num} => Sent."
                self.wa.emit(f"{num}")
                time.sleep(randint(self.sleepMin, self.sleepMax))
            except Exception:
                log.exception("SendTEXT loop exception")
                logtxt = f"Error To Number = {num} "
            finally:
                i += 1
                self.lcdNumber_reviewed.emit(i)
                self.LogBox.emit(logtxt)
        log.debug("end msg")
        self.EndWork.emit("-- Send Message completed --")
        self.stop()
        self.isRunning = False

    def SendIMG(self):
        log.debug("sent img")
        if self.remember:
            try:
                cacheList = os.listdir('temp/cache/')
            except Exception:
                cacheList = []
            if 'last_session.json' in cacheList:
                self.access_by_file("./temp/cache/last_session.json")
                log.debug('recover:last_session')
            elif len(cacheList) != 0:
                self.access_by_file(f"./temp/cache/{cacheList[0]}")
                log.debug('recover:first_file')
            else:
                self.driverBk()
                self.__driver.get(self.__URL)
        else:
            self.driverBk()
            self.__driver.get(self.__URL)
        time.sleep(2)
        while True:
            time.sleep(1)
            if self.is_logged_in():
                log.debug("login")
                logtxt = "Login Success"
                self.LogBox.emit(logtxt)
                try:
                    if self.remember:
                        self._persist_session_once()
                except Exception:
                    log.exception("Persist session (IMG)")
                break
        i = 0
        f = 0
        nf = 0
        from random import randint
        log.debug(self.Numbers)
        for num in self.Numbers:
            logtxt = ""
            try:
                self.__driver.get(f"https://web.whatsapp.com/send?phone={num}&text=&type=phone_number&app_absent=0")
                found_box = self._find_compose_box(timeout=5)
                if not found_box:
                    found_box = self._find_compose_box_js(timeout=8)
                if not found_box:
                    source_sample = self.__driver.page_source[:600]
                    if "invalid" in source_sample.lower() or "incorrect" in source_sample.lower():
                        nf += 1
                        self.lcdNumber_nwa.emit(nf)
                        logtxt = f"Number::{num} => No Send (invalid)"
                        self.nwa.emit(f"{num}")
                    else:
                        logtxt = f"Error To Number = {num} (no compose box)"
                    continue
                # Attachment flow
                # Try new possible data-icon variations
                attach_clicked = False
                attach_selectors = [
                    (By.XPATH, "//span[@data-icon='attach-menu-plus']"),
                    (By.XPATH, "//div[@role='button']//*[@data-icon='attach-menu-plus']"),
                    (By.CSS_SELECTOR, "div[title='Attach']"),
                ]
                for by_, sel_ in attach_selectors:
                    try:
                        btn = self.__driver.find_element(by_, sel_)
                        btn.click()
                        attach_clicked = True
                        break
                    except Exception:
                        continue
                if not attach_clicked:
                    logtxt = f"Error To Number = {num} (attach button not found)"
                    continue
                time.sleep(1.5)
                # File input; broaden selector
                file_input = None
                file_selectors = [
                    (By.XPATH, "//input[@type='file']"),
                    (By.CSS_SELECTOR, "input[type='file']")
                ]
                for by_, sel_ in file_selectors:
                    try:
                        file_input = self.__driver.find_element(by_, sel_)
                        if file_input:
                            break
                    except Exception:
                        pass
                if not file_input:
                    logtxt = f"Error To Number = {num} (file input not found)"
                    continue
                file_input.send_keys(self.path)
                time.sleep(2)
                # Caption compose
                if self.text and self.text.strip():
                    try:
                        self.__driver.execute_script("arguments[0].focus();", found_box)
                    except Exception:
                        pass
                    try:
                        self.copyToClipboard(self.text)
                        found_box.send_keys(Keys.CONTROL, 'v')
                    except Exception:
                        try:
                            found_box.send_keys(self.text)
                        except Exception:
                            logtxt = f"Error To Number = {num} (caption failed)"
                            continue
                    time.sleep(0.5)
                try:
                    found_box.send_keys(Keys.RETURN)
                except Exception:
                    try:
                        found_box.send_keys(Keys.ENTER)
                    except Exception:
                        logtxt = f"Error To Number = {num} (send enter failed)"
                        continue
                f += 1
                self.lcdNumber_wa.emit(f)
                logtxt = f"Number::{num} => Sent"
                self.wa.emit(f"{num}")
                time.sleep(randint(self.sleepMin, self.sleepMax))
            except Exception:
                log.exception("SendIMG loop exception")
                logtxt = f"Error To Number = {num} "
            finally:
                i += 1
                self.lcdNumber_reviewed.emit(i)
                self.LogBox.emit(logtxt)
        self.EndWork.emit("-- Send Image completed --")
        self.stop()
        self.isRunning = False

    def addAcc(self):
        try:
            log.debug("Add Account")
            if self.remember:
                if self.path == '':
                    cacheName = str(random.randint(1, 9999999))
                    self.path = cacheName
                self.save_profile(self.get_active_session(),
                                  f"./temp/cache/{self.path}")
                log.debug('File saved.')
            log.debug("thread:", self.counter_start)
            self.EndWork.emit("-- Add Account completed --")
            self.isRunning = False
        except:
            log.exception("Add Account ->:")

    def run(self):
        while self.isRunning == True:
            if self.step == 'A':
                self.ANALYZ()
            elif self.step == 'M':
                self.SendTEXT()
            elif self.step == 'I':
                self.SendIMG()
            elif self.step == 'Add':
                self.addAcc()

    # --- Session persistence helpers ---
    _session_saved_flag = False

    def _persist_session_once(self):
        """Capture and persist the current logged-in session exactly once per thread run.
        Stores single file temp/cache/last_session.json and keeps directory clean from extra files.
        """
        if self._session_saved_flag:
            return
        try:
            if not os.path.exists('temp/cache'):
                os.makedirs('temp/cache')
            # Clean other session files to enforce single-account model
            for f in os.listdir('temp/cache'):
                if f != 'last_session.json':
                    try:
                        os.remove(os.path.join('temp/cache', f))
                    except Exception:
                        pass
            # Wait until WASecretBundle present (IndexedDB ready)
            ready_timeout = time.time() + 15
            wa_session_list = []
            while time.time() < ready_timeout:
                try:
                    wa_session_list = self.__get_indexed_db()
                    if any(('WASecretBundle' in obj.get('key','')) for obj in wa_session_list):
                        break
                except Exception:
                    pass
                time.sleep(1)
            if not any(('WASecretBundle' in obj.get('key','')) for obj in wa_session_list):
                log.debug('Session not ready for persistence yet')
                return
            self.save_profile(wa_session_list, 'temp/cache/last_session.json')
            self._session_saved_flag = True
            log.debug('Session persisted (last_session.json)')
        except Exception:
            log.exception('Failed to persist session')

    # --- Compose box / element helpers ---
    def _find_compose_box(self, timeout=15):
        """Return the real message compose editable element, avoiding the search bar.
        Strategy: search within footer or container with data-testid 'conversation-compose-box'."""
        end_time = time.time() + timeout
        last_err = None
        broad_xpath = (
            "//div[@contenteditable='true' and @role='textbox' and not(contains(translate(@aria-label,'SEARCH','search'),'search')) and not(contains(translate(@aria-placeholder,'SEARCH','search'),'search'))]"
        )
        # We will collect candidates each loop to allow dynamic DOM build
        while time.time() < end_time:
            try:
                candidates = self.__driver.find_elements(By.XPATH, broad_xpath)
            except Exception as e:
                last_err = e
                candidates = []
            filtered = []
            for el in candidates:
                try:
                    # Skip search bar by data-tab or placeholder
                    tab = (el.get_attribute('data-tab') or '').strip()
                    if tab == '3':
                        continue
                    aria_ph = (el.get_attribute('aria-placeholder') or '').lower()
                    aria_lb = (el.get_attribute('aria-label') or '').lower()
                    if 'search' in aria_ph or 'search' in aria_lb:
                        continue
                    # Require plausible compose attributes
                    if not (('type a message' in aria_ph) or tab == '10' or aria_lb.startswith('type to')):
                        # Keep as fallback but lower priority
                        pass
                    size = el.size
                    if size.get('width', 0) < 200 or size.get('height', 0) < 24:
                        continue
                    filtered.append(el)
                except Exception:
                    continue
            # If multiple, choose the one lowest on the page (greatest Y) -> likely the bottom compose box
            if filtered:
                try:
                    chosen = max(filtered, key=lambda x: x.location.get('y', 0))
                    return chosen
                except Exception:
                    return filtered[0]
            time.sleep(0.4)
        if last_err:
            log.debug(f"Compose box not found: {type(last_err).__name__}")
        return None

    def _find_compose_box_js(self, timeout=10):
        """JavaScript-assisted detection of the bottom message compose box.
        Returns a Selenium WebElement or None."""
        js = """
        const candidates = [];
        const sel = document.querySelectorAll('div[contenteditable="true"][role="textbox"]');
        for(const el of sel){
           const ph=(el.getAttribute('aria-placeholder')||'').toLowerCase();
           const al=(el.getAttribute('aria-label')||'').toLowerCase();
           const tab=(el.getAttribute('data-tab')||'');
           if(ph.includes('search')||al.includes('search')||tab==='3') continue; // skip search
           const rect = el.getBoundingClientRect();
           if(rect.width < 200 || rect.height < 20) continue;
           let score = rect.top; // lower elements (greater top) preferred
           if(ph.includes('message')) score += 5000;
           if(al.startsWith('type to')) score += 3000;
           if(tab==='10') score += 2000;
           candidates.push({el, score});
        }
        if(!candidates.length) return null;
        candidates.sort((a,b)=>b.score-a.score);
        return candidates[0].el;
        """
        end = time.time() + timeout
        element = None
        while time.time() < end and element is None:
            try:
                element = self.__driver.execute_script(js)
            except Exception:
                pass
            if element is None:
                time.sleep(0.4)
        return element

    def _get_compose_box(self, timeout=12):
        """Unified compose box getter using Python + JS strategies."""
        half = max(2, timeout//2)
        box = self._find_compose_box(timeout=half)
        if not box:
            box = self._find_compose_box_js(timeout=timeout-half)
        # Final fallback: choose the deepest footer editable
        if not box:
            try:
                fallbacks = self.__driver.find_elements(By.XPATH, "//footer//div[@contenteditable='true']")
                if fallbacks:
                    box = max(fallbacks, key=lambda e: e.location.get('y',0))
            except Exception:
                pass
        if box:
            try:
                aria_ph = (box.get_attribute('aria-placeholder') or '')
                aria_lb = (box.get_attribute('aria-label') or '')
                data_tab = (box.get_attribute('data-tab') or '')
                loc = box.location
                sz = box.size
                log.debug(f"Compose box resolved tab={data_tab} ph='{aria_ph}' al='{aria_lb}' y={loc.get('y')} size={sz}")
            except Exception:
                log.debug("Compose box resolved (attribute read failed)")
        else:
            log.debug("Compose box unresolved after all strategies")
        return box
    def stop(self):
        self.isRunning = False
        log.debug('stopping thread...')
        try:
            self.__driver.quit()
        except:
            pass
        # self.terminate()

    def __init_browser(self):
        if self.__browser_choice == CHROME:
            self.__browser_options = webdriver.ChromeOptions()

            if self.__platform == 'windows':
                self.__browser_user_dir = os.path.join(os.environ['USERPROFILE'],
                                                       'Appdata', 'Local', 'Google', 'Chrome', 'User Data')
            elif self.__platform == 'linux':
                self.__browser_user_dir = os.path.join(
                    os.environ['HOME'], '.config', 'google-chrome')

        elif self.__browser_choice == FIREFOX:
            self.__browser_options = webdriver.FirefoxOptions()

            if self.__platform == 'windows':
                self.__browser_user_dir = os.path.join(
                    os.environ['APPDATA'], 'Mozilla', 'Firefox', 'Profiles')
                self.__browser_profile_list = os.listdir(
                    self.__browser_user_dir)
            elif self.__platform == 'linux':
                self.__browser_user_dir = os.path.join(
                    os.environ['HOME'], '.mozilla', 'firefox')

        self.__browser_options.headless = True
        self.__refresh_profile_list()

    def __refresh_profile_list(self):
        if self.__browser_choice == CHROME:
            self.__browser_profile_list = ['']
            for profile_dir in os.listdir(self.__browser_user_dir):
                if 'profile' in profile_dir.lower():
                    if profile_dir != 'System Profile':
                        self.__browser_profile_list.append(profile_dir)
        elif self.__browser_choice == FIREFOX:
            # TODO: consider reading out the profiles.ini
            self.__browser_profile_list = []
            for profile_dir in os.listdir(self.__browser_user_dir):
                if not profile_dir.endswith('.default'):
                    if os.path.isdir(os.path.join(self.__browser_user_dir, profile_dir)):
                        self.__browser_profile_list.append(profile_dir)

    def __get_indexed_db(self):
        self.__driver.execute_script('window.waScript = {};'
                                     'window.waScript.waSession = undefined;'
                                     'function getAllObjects() {'
                                     'window.waScript.dbName = "wawc";'
                                     'window.waScript.osName = "user";'
                                     'window.waScript.db = undefined;'
                                     'window.waScript.transaction = undefined;'
                                     'window.waScript.objectStore = undefined;'
                                     'window.waScript.getAllRequest = undefined;'
                                     'window.waScript.request = indexedDB.open(window.waScript.dbName);'
                                     'window.waScript.request.onsuccess = function(event) {'
                                     'window.waScript.db = event.target.result;'
                                     'window.waScript.transaction = window.waScript.db.transaction('
                                     'window.waScript.osName);'
                                     'window.waScript.objectStore = window.waScript.transaction.objectStore('
                                     'window.waScript.osName);'
                                     'window.waScript.getAllRequest = window.waScript.objectStore.getAll();'
                                     'window.waScript.getAllRequest.onsuccess = function(getAllEvent) {'
                                     'window.waScript.waSession = getAllEvent.target.result;'
                                     '};'
                                     '};'
                                     '}'
                                     'getAllObjects();')
        while not self.__driver.execute_script('return window.waScript.waSession != undefined;'):
            time.sleep(1)
        wa_session_list = self.__driver.execute_script(
            'return window.waScript.waSession;')
        return wa_session_list


        if profile_name is None:
            self.__start_visible_session()
        else:
            self.__start_invisible_session(profile_name)

        indexed_db = self.__get_indexed_db()

        self.__driver.quit()

        return indexed_db

    def __start_session(self, options, profile_name=None, wait_for_login=True):
        if profile_name is None:
            if self.__browser_choice == CHROME:
                self.__driver = webdriver.Chrome(options=options, service_args=["hide_console", ], service=self.service)
                self.__driver.set_window_position(0, 0)
                self.__driver.set_window_size(670, 800)
            elif self.__browser_choice == FIREFOX:
                self.__driver = webdriver.Firefox(options=options)

            self.__driver.get(self.__URL)

            if wait_for_login:
                verified_wa_profile_list = False
                while not verified_wa_profile_list:
                    time.sleep(1)
                    verified_wa_profile_list = False
                    for object_store_obj in self.__get_indexed_db():
                        if 'WASecretBundle' in object_store_obj['key']:
                            verified_wa_profile_list = True
                            break
        else:
            if self.__browser_choice == CHROME:
                options.add_argument(
                    'user-data-dir=%s' % os.path.join(self.__browser_user_dir, profile_name))
                self.__driver = webdriver.Chrome(options=options, service_args=["hide_console", ], service=self.service)
            elif self.__browser_choice == FIREFOX:
                fire_profile = webdriver.FirefoxProfile(
                    os.path.join(self.__browser_user_dir, profile_name))
                self.__driver = webdriver.Firefox(
                    fire_profile, options=options)

            self.__driver.get(self.__URL)

    def __start_visible_session(self, profile_name=None, wait_for_login=True):
        options = self.__browser_options
        options.headless = False
        self.__refresh_profile_list()

        if profile_name is not None and profile_name not in self.__browser_profile_list:
            raise ValueError(
                'The specified profile_name was not found. Make sure the name is correct.')

        self.__start_session(options, profile_name, wait_for_login)

    def __start_invisible_session(self, profile_name=None):
        self.__refresh_profile_list()
        if profile_name is not None and profile_name not in self.__browser_profile_list:
            raise ValueError(
                'The specified profile_name was not found. Make sure the name is correct.')

        self.__start_session(self.__browser_options, profile_name)

    def set_browser(self, browser):
        if type(browser) == str:
            if browser.lower() == 'chrome':
                self.__browser_choice = CHROME
            elif browser.lower() == 'firefox':
                self.__browser_choice = FIREFOX
            else:
                raise ValueError(
                    'The specified browser is invalid. Try to use "chrome" or "firefox" instead.')
        else:
            if browser == CHROME:
                pass
            elif browser == FIREFOX:
                pass
            else:
                raise ValueError(
                    'Browser type invalid. Try to use WaWebSession.CHROME or WaWebSession.FIREFOX instead.')

            self.__browser_choice = browser

    def get_active_session(self, use_profile=None):
        profile_storage_dict = {}
        use_profile_list = []
        self.__refresh_profile_list()

        if use_profile and use_profile not in self.__browser_profile_list:
            raise ValueError('Profile does not exist: %s', use_profile)
        elif use_profile is None:
            return self.__get_profile_storage()
        elif use_profile and use_profile in self.__browser_profile_list:
            use_profile_list.append(use_profile)
        elif type(use_profile) == list:
            use_profile_list.extend(self.__browser_profile_list)
        else:
            raise ValueError(
                "Invalid profile provided. Make sure you provided a list of profiles or a profile name.")

        for profile in use_profile_list:
            profile_storage_dict[profile] = self.__get_profile_storage(profile)

        return profile_storage_dict

    def create_new_session(self):
        return self.__get_profile_storage()

    def access_by_obj(self, wa_profile_list):
        verified_wa_profile_list = False
        for object_store_obj in wa_profile_list:
            if 'WASecretBundle' in object_store_obj['key']:
                verified_wa_profile_list = True
                break

        if not verified_wa_profile_list:
            raise ValueError(
                'This is not a valid profile list. Make sure you only pass one session to this method.')
        self.__start_visible_session(wait_for_login=False)
        self.__driver.execute_script('window.waScript = {};'
                                     'window.waScript.jsonObj = _jsonObj;'
                                     'window.waScript.dbName = "wawc";'
                                     'window.waScript.osName = "user";'
                                     'window.waScript.db;'
                                     'window.waScript.transaction;'
                                     'window.waScript.objectStore;'
                                     'window.waScript.clearRequest;'
                                     'window.waScript.addRequest;'
                                     'window.waScript.request = indexedDB.open(window.waScript.dbName);'
                                     'window.waScript.request.onsuccess = function(event) {'
                                     'window.waScript.db = event.target.result;'
                                     'window.waScript.transaction = window.waScript.db.transaction('
                                     'window.waScript.osName, "readwrite");'
                                     'window.waScript.objectStore = window.waScript.transaction.objectStore('
                                     'window.waScript.osName);'
                                     'window.waScript.clearRequest = window.waScript.objectStore.clear();'
                                     'window.waScript.clearRequest.onsuccess = function(clearEvent) {'
                                     'for (var i=0; i<window.waScript.jsonObj.length; i++) {'
                                     'window.waScript.addRequest = window.waScript.objectStore.add('
                                     'window.waScript.jsonObj[i]);'
                                     'window.waScript.addRequest.onsuccess = function(addEvent) {'
                                     'window.waScript.insertDone++;'
                                     '};'
                                     '}'
                                     '};'
                                     '};'
                                     '}')
        self.__driver.execute_script(
            'window.waScript.setAllObjects(arguments[0]);', wa_profile_list)

        while not self.__driver.execute_script(
                'return (window.waScript.insertDone == window.waScript.jsonObj.length);'):
            time.sleep(1)

        self.__driver.refresh()

        # while True:
        #     try:
        #         _ = self.__driver.window_handles
        #         time.sleep(1)
        #     except WebDriverException:
        #         break

    def access_by_file(self, profile_file):
        profile_file = os.path.normpath(profile_file)

        if os.path.isfile(profile_file):
            with open(profile_file, 'r') as file:
                wa_profile_list = json.load(file)

            verified_wa_profile_list = False
            for object_store_obj in wa_profile_list:
                if 'WASecretBundle' in object_store_obj['key']:
                    verified_wa_profile_list = True
                    break
            if verified_wa_profile_list:
                self.access_by_obj(wa_profile_list)
            else:
                raise ValueError('There might be multiple profiles stored in this file.'
                                 ' Make sure you only pass one WaSession file to this method.')
        else:
            raise FileNotFoundError(
                'Make sure you pass a valid WaSession file to this method.')

    def save_profile(self, wa_profile_list, file_path):
        file_path = os.path.normpath(file_path)

        verified_wa_profile_list = False
        for object_store_obj in wa_profile_list:
            if 'key' in object_store_obj:
                if 'WASecretBundle' in object_store_obj['key']:
                    verified_wa_profile_list = True
                    break
        if verified_wa_profile_list:
            with open(file_path, 'w') as file:
                json.dump(wa_profile_list, file, indent=4)
        else:
            saved_profiles = 0
            for profile_name in wa_profile_list.keys():
                profile_storage = wa_profile_list[profile_name]
                verified_wa_profile_list = False
                for object_store_obj in profile_storage:
                    if 'key' in object_store_obj:
                        if 'WASecretBundle' in object_store_obj['key']:
                            verified_wa_profile_list = True
                            break
                if verified_wa_profile_list:
                    single_profile_name = os.path.basename(
                        file_path) + '-' + profile_name
                    self.save_profile(profile_storage, os.path.join(
                        os.path.dirname(file_path), single_profile_name))
                    saved_profiles += 1
            if saved_profiles > 0:
                pass
            else:
                raise ValueError(
                    'Could not find any profiles in the list. Make sure to specified file path is correct.')
