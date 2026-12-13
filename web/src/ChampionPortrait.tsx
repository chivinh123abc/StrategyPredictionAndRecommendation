export default function ChampionPortrait({name, image, small = false}: {name?: string; image?: string; small?: boolean}) {
  return <span aria-hidden="true" className={`portrait ${small ? 'small' : ''}`}>
    {name?.slice(0, 2).toUpperCase() || '-'}
    {image && <img key={image} src={image} alt="" draggable={false} loading="lazy" onError={event => { event.currentTarget.hidden = true }} />}
  </span>
}
