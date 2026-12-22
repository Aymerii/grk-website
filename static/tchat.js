function charger_messages(){
    fetch("/messages")
        .then(res => res.text())
        .then(text => document.getElementById("les_messages").innerHTML = text);
}

charger_messages();
setInterval(charger_messages,2000);
