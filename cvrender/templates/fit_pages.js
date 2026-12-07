(function(minScale) {
    const root = document.documentElement;
    const pages = Array.from(document.querySelectorAll('.page'));

    function fits(sheet) {
        const style = getComputedStyle(sheet);
        const content = sheet.querySelector('.page-content');

        const available = parseFloat(style.minHeight)
            - parseFloat(style.paddingTop)
            - parseFloat(style.paddingBottom)
            - parseFloat(style.borderTopWidth)
            - parseFloat(style.borderBottomWidth);

        return content.getBoundingClientRect().height <= available - 1
            && content.scrollWidth <= content.clientWidth + 1;
    }

    for (let percent = 100; percent >= minScale; percent--) {
        root.style.setProperty('--content-scale', percent / 100);

        if (pages.every(fits))
            return percent / 100;
    }

    return null;
})