const iconsBig = {
    1 : "/static/iconsBig/rocket.png",
    2 : "/static/iconsBIg/aircraft.png",
    6 : "/static/iconsBIg/aircraft.png",
    10 : "/static/iconsBig/terrorist.png",
    13 : "/static/iconsBig/terrorist.png"
}

function addAlert(objects) {
    console.log(objects);
    const alertList = document.getElementById('alert-list');
    const listItem = document.createElement('li');
    let text = "";
    for (let i = 0; i < objects.length; i++){
        text += `${objects[i]['name_full']}`;
        if (i != objects.length -1) text += ", "
    }
    text += "";
    listItem.innerHTML = "<b>" + text + "</b>" + `<p class="label">${objects[0]['alertTime']} • ${objects[0]['category']}</p>`;
    if (objects[0]["play"] && notificationsAllowed){
        let notifIcon = "/static/iconsBig/general.png";
        if (iconsBig[objects[0]['numCat']] != undefined) notifIcon = iconsBig[objects[0]['numCat']] 
        const notification = new Notification(objects[0]['category'], { body: text, icon: notifIcon });
    }
    alertList.appendChild(listItem);
}

window. addEventListener("load", function() {
    const alertWindow = document.getElementById("alert-window");
    const mobileFullscreenButton = document.getElementById("mobile-fullscreen-button");

    mobileFullscreenButton.addEventListener("click", function() {
        if (alertWindow.style.height !== "100vh") {
            alertWindow.style.height = "100vh";
            mobileFullscreenButton.textContent = "Close Full Screen";
        } else {
            alertWindow.style.height = "150px";
            mobileFullscreenButton.textContent = "Open Full Screen";
        }
    });
});

