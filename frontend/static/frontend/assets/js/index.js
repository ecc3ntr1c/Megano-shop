var mix = {
    methods: {
        getBanners() {
            this.getData("/api/banners")
                .then(data => {
                    this.banners = data
                })
                .catch(() => {
                    this.banners = []
                    console.warn('Ошибка при получении баннеров')
                })
        },

        getPopularProducts() {
            this.getData("/api/products/popular/")
                .then(data => {
                    this.popularCards = data
                })
                .catch((error) => {
                    console.log('----', error)
                    this.popularCards = []
                    console.warn('Ошибка при получении списка популярных товаров')
                })
        },

        getLimitedProducts() {
            this.getData("/api/products/limited/")
                .then(data => {
                    this.limitedCards = data.slice(0, 16)

                    this.$nextTick(() => {
                        this.syncLimitedScroll()
                    })
                })
                .catch(() => {
                    this.limitedCards = []
                    console.warn('Ошибка при получении списка лимитированных товаров')
                })
        },

        getLimitedStep() {
            const viewport = this.$refs.limitedViewport

            if (!viewport) {
                return 0
            }

            const item = viewport.querySelector('.LimitedCarousel-item')

            if (!item) {
                return viewport.clientWidth
            }

            const track = viewport.querySelector('.LimitedCarousel-track')
            const trackStyles = track ? window.getComputedStyle(track) : null
            const gap = trackStyles ? parseFloat(trackStyles.columnGap || trackStyles.gap || 0) : 0

            return item.getBoundingClientRect().width + gap
        },

        nextLimited() {
            const viewport = this.$refs.limitedViewport

            if (!viewport) {
                return
            }

            viewport.scrollBy({
                left: this.getLimitedStep(),
                behavior: 'smooth',
            })
        },

        prevLimited() {
            const viewport = this.$refs.limitedViewport

            if (!viewport) {
                return
            }

            viewport.scrollBy({
                left: -this.getLimitedStep(),
                behavior: 'smooth',
            })
        },

        syncLimitedScroll() {
            const viewport = this.$refs.limitedViewport

            if (!viewport) {
                this.limitedScrollPercent = 0
                return
            }

            const maxScroll = viewport.scrollWidth - viewport.clientWidth

            if (maxScroll <= 0) {
                this.limitedScrollPercent = 0
                return
            }

            this.limitedScrollPercent = Math.round((viewport.scrollLeft / maxScroll) * 100)
        },
        
    },

    mounted() {
        this.getBanners()
        this.getPopularProducts()
        this.getLimitedProducts()
    },

    data() {
        return {
            banners: [],
            popularCards: [],
            limitedCards: [],

            limitedPerPage: 4,
            limitedScrollPercent: 0,
        }
    }
}