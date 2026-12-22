let ancien = "";

function charger_messages(){
    fetch("/messages")
        .then(res => res.text())
        .then(text => {
            if(text != ancien){
                let cadre = document.getElementById("les_messages");
                cadre.innerHTML = text;
                cadre.scrollTop = cadre.scrollHeight;
                ancien = text;
            }
        });
}

charger_messages();
setInterval(charger_messages,2000);
