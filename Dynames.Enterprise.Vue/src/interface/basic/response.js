function isExpired(result, vue) {
	switch (result.code) {
		case 1:
			if (result.data == 'Authorization timeout') {
				if(localStorage.getItem('token')){
					vue.$store.dispatch("logout",{
						vue:vue,
						message:'登录过期，请重新登录！',
						type:'warning'
					});
				}
			}
			return;
		case 0:
			return true;
		default:
			return false;
	}
}

export {isExpired};
