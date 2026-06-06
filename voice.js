// ===== GLOBAL VOICE ASSISTANT =====

let recognition;

function getLang() {
let lang = localStorage.getItem("language") || "en";

```
if (lang === "te") return "te-IN";
if (lang === "hi") return "hi-IN";

return "en-IN";
```

}

function speak(text) {

```
window.speechSynthesis.cancel();

let msg = new SpeechSynthesisUtterance(text);

msg.lang = getLang();

speechSynthesis.speak(msg);
```

}

function startVoice() {

```
const SpeechRecognition =
    window.SpeechRecognition ||
    window.webkitSpeechRecognition;

if (!SpeechRecognition) {
    alert("Use Google Chrome");
    return;
}

recognition = new SpeechRecognition();

recognition.lang = getLang();
recognition.interimResults = false;
recognition.continuous = false;

recognition.start();

recognition.onresult = function(event) {

    let text =
    event.results[0][0].transcript.toLowerCase();

    handleCommand(text);
    fillInputs(text);
};
```

}

function fillInputs(text) {

```
let active =
document.activeElement;

if (
    active &&
    (
        active.tagName === "INPUT" ||
        active.tagName === "TEXTAREA"
    )
) {
    active.value = text;
}
```

}

function handleCommand(text) {

```
if (
    text.includes("login") ||
    text.includes("లాగిన్") ||
    text.includes("लॉगिन")
) {
    location.href = "/login";
}

else if (
    text.includes("register") ||
    text.includes("రిజిస్టర్") ||
    text.includes("रजिस्टर")
) {
    location.href = "/register";
}

else if (
    text.includes("add job") ||
    text.includes("ఉద్యోగం") ||
    text.includes("नौकरी जोड़ो")
) {
    location.href = "/add_job";
}

else if (
    text.includes("home") ||
    text.includes("హోమ్") ||
    text.includes("होम")
) {
    location.href = "/";
}
```

}

window.onload = function() {

```
let page =
document.title.toLowerCase();

if(page.includes("welcome"))
    speak("Welcome to Job Portal");

if(page.includes("login"))
    speak("Please enter username and password");

if(page.includes("register"))
    speak("Please enter registration details");

if(page.includes("add"))
    speak("Please add job details");
```

}
