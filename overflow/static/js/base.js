
const apiUrlPrefix = '/api/v1/' //This one was url prefix that will make easy
window.addEventListener('load', (event)=>{

    $('.flash-cross').on(       //flash message event
        'click',
        (e)=>{      /// remove flash messages
            let target = $('.flash-cross')
            let parent = $(target).parent()
            parent.css('display', 'none')
        })
    let cookie = getCookies()
    if(cookie.pass_key != undefined){
        //send request to get user profile-pic url
        let urlPromise = new Promise(async (resolve, reject)=>{
            var cookies = getCookies()
            let response = await getData(`${apiUrlPrefix}profile_pic/`,{
                pass_key: cookies.pass_key
            })
        if(response.status == 200){
            // console.log('Here data ', response.json());
            // $('#profile-pic').attr('src',response.data.profile_pic_url)
            return resolve(response.json())
        }
        return reject(response.status)
        })
        urlPromise.then(({profileUrl})=>{
            let img = document.querySelector('img.profile-icon')
            if(img === null)
                console.log('Anonymous user');
            img.src = profileUrl
        }, (error)=>{
            console.error('Error while getting profile picture ', error)
        })
    }
    
})
//in future when api url update


// functions start from here
function haveClass(ele, className){
    ///This will check that the element containe the className 
    //or not and return boolean value
    let classList = ele.classList
    for(let i=0; i<classList.length; i++){
        if (className.trim() == classList[i].trim()){
            return true
        }
    }
    return false
}

function getDesireParent(ele, desireClass){
    //in case of event handling sometime there got target
    //element on which click not the desire on which event attach
    //so, this function will return that desire element on which 
    //event attach
    while(true){
        if(haveClass(ele, desireClass)){
            return ele
        }
        ele = ele.parentNode
        if(ele.tagName.toLowerCase() == 'body')
            break
    }
    console.log('Here reach undefine');
    return undefined
}

function getDesireChild(el, desireClass){
    let children = el.children
    for(let i=0; i < children.length ; i++){
        if(haveClass(children[i], desireClass))
            return children[i]
        }
    return undefined
}

function getCookies() {
    let cookies = document.cookie
    let cookiesArray = cookies.split(';')
    let cookieObject = {}
    for(let i = 0; i < cookiesArray.length; i++){
        let keyValue = cookiesArray[i].split('=')
        try{
            cookieObject[keyValue[0].trim()]=keyValue[1].trim()
        }catch (TypeError){
            console.log('Here got undefine value.');
        }
    }
    return cookieObject
}

async function getData(url, data){
    // This will send post request to server
    try{
        const response = await fetch(url, {
            method: "POST",
            headers:{
                'Content-Type': 'application/json; cahrset=utf-8'
            },
            body : JSON.stringify(data)
        });
        // const result = await response.json();
        return response
    }catch (error){
            console.error(error.message)
    }
}

async function fetchProfileUrl(fulfill, reject) {
   
}

function gotData(data) {
    console.log('Here data ', data);
}

function reject(res){
    console.log('HEre got rejection ', res);
    
}

