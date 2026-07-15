var mix = {
    methods: {
        getInputValue(selector) {
            const element = document.querySelector(selector)
            return element ? element.value.trim() : ''
        },

        formatCardNumber() {
            const digits = String(this.number || '')
                .replace(/\D/g, '')
                .slice(0, 16)

            this.number = digits
                .replace(/(.{4})/g, '$1 ')
                .trim()
        },

        formatDigits(fieldName, maxLength) {
            this[fieldName] = String(this[fieldName] || '')
                .replace(/\D/g, '')
                .slice(0, maxLength)
        },

        submitPayment() {
            const parts = location.pathname.split('/').filter(Boolean)

            const orderId = parts[0] === 'payment' && parts[1]
                ? Number(parts[1])
                : null

            if (!Number.isFinite(orderId)) {
                console.warn('Не удалось определить id заказа для оплаты')
                return
            }

            const cleanNumber = String(this.number).replace(/\D/g, '')
            const month = this.getInputValue('#month') || this.month
            const year = this.getInputValue('#year') || this.year
            const name = this.name
            const code = this.code

            if (cleanNumber.length !== 16) {
                alert('Номер карты должен содержать 16 цифр')
                return
            }

            const payload = {
                name: name,
                number: cleanNumber,
                year: year,
                month: month,
                code: code,
            }

            console.log('PAYMENT PAYLOAD:', payload)

            this.postData(`/api/payment/${orderId}/`, payload)
                .then(() => {
                    alert('Успешная оплата')
                    location.assign(`/orders/${orderId}/`)
                })
                .catch((error) => {
                    console.warn('Ошибка при оплате', error.response?.data)
                    location.assign(`/orders/${orderId}/`)
                })
        }
    },

    data() {
        return {
            number: '',
            month: '',
            year: '',
            name: '',
            code: '',
        }
    }
}