/**
 * Official ReadyPackets channel snapshot verified December 27, 2026.
 * Source: docs/YOUTUBE_VIDEO_SOURCE_2026-12-27.json and the official videos page.
 * Numbered videos map directly to the same numbered Product Matrix v4 packet.
 * This is build-time data, not a provider API or automatic channel sync.
 */
export const tutorialChannel = "https://www.youtube.com/@ReadyPackets";
export const tutorialVideos = [
  { id: "8yhyoRTAix8", title: "Company Overview", anchor: "company-overview", packetNumber: null, duration: "3:23" },
  { id: "Rf2ccqA9Hck", title: "Packet 1", anchor: "packet-01", packetNumber: "01", duration: "1:47" },
  { id: "Q2rzpBO6wDo", title: "Packet 2", anchor: "packet-02", packetNumber: "02", duration: "2:36" },
  { id: "q25nVYmujYM", title: "Packet 3", anchor: "packet-03", packetNumber: "03", duration: "2:16" },
  { id: "neanF-Gpc4w", title: "Packet 4", anchor: "packet-04", packetNumber: "04", duration: "2:08" },
  { id: "o0x4x9Ym_3U", title: "Packet 5", anchor: "packet-05", packetNumber: "05", duration: "2:07" },
  { id: "HdivkKw4N6I", title: "Packet 6", anchor: "packet-06", packetNumber: "06", duration: "2:13" },
  // The provider thumbnail contains a discount claim; keep the public site price-free.
  { id: "G4ihEgnN81A", title: "Packet 7", anchor: "packet-07", packetNumber: "07", duration: "2:29", preview: "text" },
];

export function videoUrl(video) {
  return `https://www.youtube.com/watch?v=${video.id}`;
}

export function packetTutorial(number) {
  const video = tutorialVideos.find((item) => item.packetNumber === number);
  if (!video) throw new Error(`Missing tutorial for packet ${number}`);
  return video;
}
