var mix = {
    computed: {
        tags() {
            if (!this.product?.tags) return []
            return this.product.tags
        }
    },
    methods: {
        changeCount(value) {
            this.count = this.count + value
            if (this.count < 1) this.count = 1
        },
        getProduct() {
            const productId = location.pathname.startsWith('/product/')
                ? Number(location.pathname.replace('/product/', '').replace('/', ''))
                : null
            this.getData(`/api/product/${productId}/`).then(data => {
                this.product = {
                    ...this.product,
                    ...data
                }
                if (data.images.length)
                    this.activePhoto = 0
            }).catch(() => {
                this.product = {}
                console.warn('Ошибка при получении товара')
            })
        },
        submitReview() {
            if (!String(this.review.text || '').trim()) {
                alert('Введите текст отзыва')
                return
            }

            this.postData(`/api/product/${this.product.id}/reviews/`, {
                text: this.review.text,
                rate: this.review.rate
            }).then(({data}) => {
                this.product.reviews = data
                alert('Отзыв опубликован')

                this.review.text = ''
                this.review.rate = 5
            }).catch((error) => {
                console.warn('Ошибка при публикации отзыва', error.response?.data)
                alert('Не удалось опубликовать отзыв')
            })
        },
        setActivePhoto(index) {
            this.activePhoto = index
        }
    },
    mounted() {
        this.getProduct();
    },
    data() {
        return {
            product: {},
            activePhoto: 0,
            count: 1,
            review: {
                author: '',
                email: '',
                text: '',
                rate: 5
            }
        }
    },
}