// Hash the ordered image names, dimensions and decoded RGB bytes.
// PNG encoders can produce different byte streams for the same pixels.
const fs = require('node:fs')
const {createHash} = require('node:crypto')
const sharp = require('sharp')

async function verify() {
  const hash = createHash('sha256')
  const names = fs.readdirSync('.').filter(name => name.endsWith('.png')).sort()
  for (const name of names) {
    const {data, info} = await sharp(name).raw().toBuffer({resolveWithObject: true})
    if (info.channels !== 3) throw Error('Expected RGB in ' + name)
    hash.update(name + '\0' + info.width + 'x' + info.height + '\0')
    hash.update(data)
  }
  if (hash.digest('hex') !== '96149a432c699486e11c3058847a08e38ac3a3492bb6aea405b541ef56b44a43') {
    throw Error('Names, dimensions or RGB data differ from archived images')
  }
  console.log('OK: ' + names.length + ' archived RGB images matched')
}

verify().catch(error => {console.error(error); process.exitCode = 1})
