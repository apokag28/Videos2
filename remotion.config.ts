import { Config } from "@remotion/cli/config";

// Export defaults: H.264 MP4, yuv420p, high quality, BT.709 for YouTube.
Config.setCodec("h264");
Config.setPixelFormat("yuv420p");
Config.setCrf(16);
Config.setColorSpace("bt709");
Config.setVideoImageFormat("jpeg");
Config.setJpegQuality(95);

// Never replace an existing render without permission.
Config.setOverwriteOutput(false);
