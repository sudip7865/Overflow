window.addEventListener('load', (e)=>{
    
    $('.cross').on(
        'click',
        (e) => {
            let target = e.target
            let grandParent = target.parentElement.parentElement
            // console.log('Here was target ', grandParent)
            grandParent.style.height = 0
            setTimeout((e) => {
                grandParent.style.display = 'none'
            }, 1000)
        })

    $('.like').on('click', async (event)=>{
        // console.log(event.target);
        let target = getDesireParent(event.target, 'post')      //element that attach event
        let postId = $(target).data('postid')
        
        await likePost(postId)
    })

    $('.dislike').on('click', async (event)=>{
        let target = getDesireParent(event.target, 'post')      //element that attach event
        let postId = $(target).data('postid')
        
        await dislikePost(postId)
    })

    setActiveButton()   //set active button between all and follow 
})

            // function start from here
function ajax(url, data, success, error){
    // console.log("Here get data ", data);
    
    $.ajax({
        type: 'POST',
        url: url,
        data: JSON.stringify(data),
        // data: JSON.stringify({pass_key: 'skila'}),
        contentType: 'application/json; charset=utf-8',
        dataType: 'json',
        success: success,
        error: error
    })

}

async function likePost(postId) {
    let cookies = getCookies()
    let data = {
        pass_key: cookies.pass_key,
        post_id: postId
    }
    let url = '/api/v1/like/'
    try{
        let response = await getData(url, data)
        if (response.status != 202){    //above url will return 201 status code
            throw new Error(`Got ${response.status} in like operation`)
        }
        let result = await response.json()
        handleLike(result)
        //handle like
    }catch (error){
        console.error(error)
    }
}

async function dislikePost(postId) {
    let cookies = getCookies()
    let data = {
        pass_key: cookies.pass_key,
        post_id: postId
    }
    let url = '/api/v1/dislike/'
    try{
        let response = await getData(url, data)
        if (response.status != 202){    //above url will return 201 status code
            throw new Error(`Got ${response.status} in like operation`)
        }
        let result = await response.json()
        handleDislike(result)
        //handle like
    }catch (error){
        console.error(error)
    }
}

function handleLike(data){
    let post = document.getElementById(data.postId)
    //post was li.like which have div.post-footer and inside that
    //have p.like
    // let likeCon=post.children[2].children[]    //have 3 element and last one was target
    let likeEl = getDesireChild(getDesireChild(post, 'post-footer'), 'like')
    let thumpsUp = getDesireChild(likeEl, 'bi')
    let likeSpan = getDesireChild(likeEl, 'like-count')
    if(data.like){//true mean add fill thumps up & like +1
        thumpsUp.classList.remove('bi-hand-thumbs-up')
        thumpsUp.classList.add('bi-hand-thumbs-up-fill')
        likeSpan.textContent = Number(likeSpan.textContent.trim()) + 1

    }else{  //false mean add non-fill thumps up & like -1
        thumpsUp.classList.remove('bi-hand-thumbs-up-fill')
        thumpsUp.classList.add('bi-hand-thumbs-up')
        likeSpan.textContent = Number(likeSpan.textContent.trim()) - 1
    }
}



function handleDislike(data){
    let post = document.getElementById(data.postId)
    //post was li.like which have div.post-footer and inside that
    //have p.like
    // let likeCon=post.children[2].children[]    //have 3 element and last one was target
    let dislikeEl = getDesireChild(getDesireChild(post, 'post-footer'), 'dislike')
    let thumpsDown = getDesireChild(dislikeEl, 'bi')
    let dislikeSpan = getDesireChild(dislikeEl, 'dislike-count')
    if(data.dislike){//true mean add fill thumps up & like +1
        thumpsDown.classList.remove('bi-hand-thumbs-down')
        thumpsDown.classList.add('bi-hand-thumbs-down-fill')
        dislikeSpan.textContent = Number(dislikeSpan.textContent.trim()) + 1

    }else{  //false mean add non-fill thumps up & like -1
        thumpsDown.classList.remove('bi-hand-thumbs-down-fill')
        thumpsDown.classList.add('bi-hand-thumbs-down')
        dislikeSpan.textContent = Number(dislikeSpan.textContent.trim()) - 1
    }
}

function setActiveButton(){
    ///This will set active button using cookies filter
    //between all and followd btn
    let cookies = getCookies()
    let filter = cookies.filter || 'all'
    let activeBtn = getDesireChild(document.querySelector('.filter'), 'active')
    if(activeBtn.id != filter){
        let targetBtn = document.getElementById(filter)
        activeBtn.classList.remove('active')    //remove active class
        activeBtn.classList.remove('btn-secondary')    //remove active class
        targetBtn.classList.add('active')    //add active class
        targetBtn.classList.add('btn-secondary')    //add active class
    }
}