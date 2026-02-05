/**
 * 한국 로또 정보 시스템 - 메인 JavaScript
 */

// 로딩 모달 표시
function showLoading() {
    const loadingModal = new bootstrap.Modal(document.getElementById('loadingModal'));
    loadingModal.show();
}

// 로딩 모달 숨김
function hideLoading() {
    const loadingModal = bootstrap.Modal.getInstance(document.getElementById('loadingModal'));
    if (loadingModal) {
        loadingModal.hide();
    }
}

// Toast 메시지 표시
function showToast(message, type = 'info') {
    // Toast 컨테이너 생성 (없는 경우)
    let toastContainer = document.querySelector('.toast-container');
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.className = 'toast-container';
        document.body.appendChild(toastContainer);
    }

    // Toast 요소 생성
    const toastId = 'toast-' + Date.now();
    const toastHtml = `
        <div id="${toastId}" class="toast" role="alert" aria-live="assertive" aria-atomic="true">
            <div class="toast-header bg-${type} text-white">
                <i class="bi bi-info-circle me-2"></i>
                <strong class="me-auto">알림</strong>
                <button type="button" class="btn-close btn-close-white" data-bs-dismiss="toast"></button>
            </div>
            <div class="toast-body">
                ${message}
            </div>
        </div>
    `;

    // DOM에 추가
    toastContainer.insertAdjacentHTML('beforeend', toastHtml);

    // Toast 표시
    const toastElement = document.getElementById(toastId);
    const toast = new bootstrap.Toast(toastElement, {
        autohide: true,
        delay: 3000
    });
    toast.show();

    // Toast 제거 (숨김 후)
    toastElement.addEventListener('hidden.bs.toast', function() {
        toastElement.remove();
    });
}

// 에러 메시지 표시
function showError(message) {
    showToast(message, 'danger');
}

// 성공 메시지 표시
function showSuccess(message) {
    showToast(message, 'success');
}

// 숫자 포맷팅
function formatNumber(num) {
    return num.toLocaleString('ko-KR');
}

// 날짜 포맷팅
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('ko-KR', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
}

// API 호출 헬퍼
async function apiCall(url, options = {}) {
    try {
        const response = await fetch(url, {
            ...options,
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            }
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || '요청 처리 중 오류가 발생했습니다.');
        }

        return data;
    } catch (error) {
        console.error('API 호출 오류:', error);
        throw error;
    }
}

// CSV 다운로드
function downloadCSV(url, filename) {
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}

// 페이지 새로고침
function refreshPage(delay = 0) {
    setTimeout(() => {
        location.reload();
    }, delay);
}

// 로또 번호 HTML 생성
function createLottoNumberHTML(number, isBonus = false) {
    const bonusClass = isBonus ? 'bonus' : '';
    return `<span class="lotto-ball small ${bonusClass}">${number}</span>`;
}

// 로또 번호 배열 HTML 생성
function createLottoNumbersHTML(numbers, bonusNumber = null) {
    let html = numbers.map(num => createLottoNumberHTML(num)).join(' ');
    if (bonusNumber !== null) {
        html += ' ' + createLottoNumberHTML(bonusNumber, true);
    }
    return html;
}

// 금액 포맷팅
function formatCurrency(amount) {
    return amount.toLocaleString('ko-KR') + '원';
}

// 백그라운드 작업 상태 확인
async function checkBackgroundTask(taskId, callback, interval = 2000) {
    const intervalId = setInterval(async () => {
        try {
            const response = await fetch(`/api/task/${taskId}`);
            const data = await response.json();

            if (data.status === 'completed') {
                clearInterval(intervalId);
                callback(null, data);
            } else if (data.status === 'failed') {
                clearInterval(intervalId);
                callback(new Error(data.error), null);
            }
        } catch (error) {
            clearInterval(intervalId);
            callback(error, null);
        }
    }, interval);
}

// 전역 에러 핸들러
window.addEventListener('error', function(event) {
    console.error('전역 오류:', event.error);
});

// 전역 Promise rejection 핸들러
window.addEventListener('unhandledrejection', function(event) {
    console.error('처리되지 않은 Promise rejection:', event.reason);
});

// DOMContentLoaded 이벤트
document.addEventListener('DOMContentLoaded', function() {
    console.log('한국 로또 정보 시스템 로드 완료');

    // 모든 로딩 인디케이터에 페이드인 애니메이션 추가
    document.querySelectorAll('.card').forEach(card => {
        card.classList.add('fade-in');
    });
});

// Export functions for use in other scripts
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        showLoading,
        hideLoading,
        showToast,
        showError,
        showSuccess,
        formatNumber,
        formatDate,
        apiCall,
        downloadCSV,
        refreshPage,
        createLottoNumberHTML,
        createLottoNumbersHTML,
        formatCurrency
    };
}
