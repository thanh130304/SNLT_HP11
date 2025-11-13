$(document).ready(function() {
    $('.status-select').change(function() {
        let student_id = $(this).data('id');
        let status = $(this).val();
        $.post('/update_status', {id: student_id, status: status}, function(data){
            if(data.status === 'success'){
                console.log('Đã lưu trạng thái!');
            } else {
                alert('Lỗi: ' + data.message);
            }
        });
    });
});
