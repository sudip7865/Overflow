
$("#form").on("focusout", (event) => {
  let target = event.target
  
  if($(target).attr('name') == 'username'){
    //send post request to check username is valid or not
    $.post('/main/username/', {
      username: $(target).val(),
      csrfmiddlewaretoken: $('input[name="csrfmiddlewaretoken"]').val()
    }, (data)=>{
      console.log('Here I got data ', data)
    })
    
  }
});