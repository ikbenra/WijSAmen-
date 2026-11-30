package org.wijsamen.wijgem;
import android.app.*;
import android.os.*;
import android.graphics.*;
import android.hardware.camera2.*;
import android.media.*;
import android.view.*;
import android.widget.*;
import java.io.*;
import java.util.*;
public class MainActivity extends Activity {
 String cameraId="0"; float maxFocus=10f; int minIso=26,maxIso=3368; long minTime=1000000,maxTime=250000000; boolean hasFlash=true; TextureView view; TextView status; SeekBar focus,iso,exposure; CheckBox torch;
 CameraDevice camera; CameraCaptureSession session; ImageReader reader; Surface preview;
 Handler h=new Handler(Looper.getMainLooper()); boolean active=false;
 int[] times={1000000,4000000,16000000,33000000,66000000,125000000,250000000};
 Float overrideFocus=null; boolean autofocus=true; boolean autoExposure=true; boolean scanning=false; int step=0; double best=-1; int bestFocus=0; Float actualFocus; Long actualTime; Integer actualIso; int generation=0;
 void say(String s){status.setText(s);}
 @Override public void onCreate(Bundle state){super.onCreate(state);
 LinearLayout l=new LinearLayout(this);l.setOrientation(1);
 status=new TextView(this);l.addView(status);say("WijGem 0.4");
 view=new TextureView(this);l.addView(view,new LinearLayout.LayoutParams(-1,0,1));
 focus=bar(l,"Focus 0–10 diopter",100,90);
 iso=bar(l,"ISO 26–3368",3342,174);
 exposure=bar(l,"Belichting 1–250 ms",6,3);
 torch=new CheckBox(this);torch.setText("LED");l.addView(torch);torch.setOnCheckedChangeListener((v,c)->{scanning=false;generation++;refresh();});
 Button shot=new Button(this);shot.setText("Maak meetfoto");l.addView(shot);shot.setOnClickListener(v->capture());
 Button auto=new Button(this);auto.setText("Zoek scherpte");l.addView(auto);auto.setOnClickListener(v->startScan());
 CheckBox af=new CheckBox(this);af.setText("Samsung autofocus");af.setChecked(true);l.addView(af);af.setOnCheckedChangeListener((v,c)->{autofocus=c;scanning=false;generation++;refresh();});
 CheckBox ae=new CheckBox(this);ae.setText("Automatische belichting");ae.setChecked(true);l.addView(ae);ae.setOnCheckedChangeListener((v,c)->{autoExposure=c;refresh();});
 Button trigger=new Button(this);trigger.setText("Stel nu scherp");l.addView(trigger);trigger.setOnClickListener(v->{if(!autofocus||session==null)return;try{CaptureRequest.Builder b=camera.createCaptureRequest(CameraDevice.TEMPLATE_PREVIEW);b.addTarget(preview);settings(b);b.set(CaptureRequest.CONTROL_AF_TRIGGER,CaptureRequest.CONTROL_AF_TRIGGER_START);session.capture(b.build(),null,h);}catch(Exception e){say(e.toString());}});
 Button probe=new Button(this);probe.setText("Test focusschalen");l.addView(probe);
 probe.setOnClickListener(v->{if(session==null)return;Float reference=actualFocus;af.setChecked(false);float[] values={0f,0.001f,0.01f,0.05f,0.1f,0.25f,0.5f,1f,2f,4f,6f,8f,10f,reference==null?5f:Math.max(0f,Math.min(10f,reference))};scanning=true;scaleTest(values,0,++generation);});
 Spinner selector=new Spinner(this);l.addView(selector,1);
 try{CameraManager cm=(CameraManager)getSystemService(CAMERA_SERVICE);String[] ids=cm.getCameraIdList();String[] labels=new String[ids.length];for(int i=0;i<ids.length;i++){CameraCharacteristics c=cm.getCameraCharacteristics(ids[i]);labels[i]="Camera "+ids[i]+" | "+Arrays.toString(c.get(CameraCharacteristics.LENS_INFO_AVAILABLE_FOCAL_LENGTHS))+" mm | focus "+c.get(CameraCharacteristics.LENS_INFO_MINIMUM_FOCUS_DISTANCE);}
 selector.setAdapter(new ArrayAdapter<String>(this,android.R.layout.simple_spinner_dropdown_item,labels));
 selector.setOnItemSelectedListener(new android.widget.AdapterView.OnItemSelectedListener(){public void onNothingSelected(android.widget.AdapterView<?> p){} public void onItemSelected(android.widget.AdapterView<?> p,View v,int pos,long id){if(cameraId.equals(ids[pos]))return;cameraId=ids[pos];close();if(view.isAvailable())open();}});
 }catch(Exception e){say(e.toString());}
 setContentView(l);
 view.setSurfaceTextureListener(new TextureView.SurfaceTextureListener(){
 public void onSurfaceTextureAvailable(SurfaceTexture t,int w,int z){open();}
 public void onSurfaceTextureSizeChanged(SurfaceTexture t,int w,int z){}
 public boolean onSurfaceTextureDestroyed(SurfaceTexture t){close();return true;}
 public void onSurfaceTextureUpdated(SurfaceTexture t){}
 });
 }
 SeekBar bar(LinearLayout l,String name,int max,int value){
 TextView label=new TextView(this);label.setText(name);l.addView(label);
 SeekBar s=new SeekBar(this);s.setMax(max);s.setProgress(value);l.addView(s);
 s.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener(){
 public void onProgressChanged(SeekBar b,int p,boolean u){if(u){scanning=false;generation++;if(b==focus){overrideFocus=null;if(autofocus)return;}if((b==iso||b==exposure)&&autoExposure)return;refresh();}}
 public void onStartTrackingTouch(SeekBar b){}
 public void onStopTrackingTouch(SeekBar b){}
 });return s;}
 @Override protected void onResume(){super.onResume();active=true;if(view.isAvailable())open();}
 @Override protected void onPause(){active=false;close();super.onPause();}
 void close(){scanning=false;generation++;if(session!=null){session.close();session=null;}if(camera!=null){camera.close();camera=null;}if(reader!=null){reader.close();reader=null;}if(preview!=null){preview.release();preview=null;}}
 boolean opening=false;
 void open(){if(!active||camera!=null||opening)return;
 if(checkSelfPermission(android.Manifest.permission.CAMERA)!=0){requestPermissions(new String[]{android.Manifest.permission.CAMERA},1);return;}
 try{opening=true;CameraManager m=(CameraManager)getSystemService(CAMERA_SERVICE);
 CameraCharacteristics cc=m.getCameraCharacteristics(cameraId); Float mf=cc.get(CameraCharacteristics.LENS_INFO_MINIMUM_FOCUS_DISTANCE);maxFocus=mf==null?0:mf; android.util.Range<Integer> ir=cc.get(CameraCharacteristics.SENSOR_INFO_SENSITIVITY_RANGE);if(ir!=null){minIso=ir.getLower();maxIso=ir.getUpper();} android.util.Range<Long> tr=cc.get(CameraCharacteristics.SENSOR_INFO_EXPOSURE_TIME_RANGE);if(tr!=null){minTime=tr.getLower();maxTime=tr.getUpper();}hasFlash=Boolean.TRUE.equals(cc.get(CameraCharacteristics.FLASH_INFO_AVAILABLE));focus.setEnabled(maxFocus>0);torch.setEnabled(hasFlash);m.openCamera(cameraId,new CameraDevice.StateCallback(){
 public void onOpened(CameraDevice c){opening=false;if(!active||!c.getId().equals(cameraId)){c.close();if(active)open();return;}camera=c;setup();}
 public void onDisconnected(CameraDevice c){opening=false;c.close();close();}
 public void onError(CameraDevice c,int e){opening=false;c.close();close();say("Camera error "+e);}
 },h);}catch(Exception e){opening=false;say(e.toString());}}
 @Override public void onRequestPermissionsResult(int r,String[] p,int[] g){super.onRequestPermissionsResult(r,p,g);if(g.length>0&&g[0]==0)open();else say("Camera permission required");}
 void setup(){try{
 SurfaceTexture t=view.getSurfaceTexture();t.setDefaultBufferSize(1280,720);preview=new Surface(t);
 CameraManager m=(CameraManager)getSystemService(CAMERA_SERVICE);
 android.util.Size[] sizes=m.getCameraCharacteristics(cameraId).get(CameraCharacteristics.SCALER_STREAM_CONFIGURATION_MAP).getOutputSizes(ImageFormat.JPEG);
 android.util.Size size=Collections.max(Arrays.asList(sizes),(a,b)->Long.compare((long)a.getWidth()*a.getHeight(),(long)b.getWidth()*b.getHeight()));
 reader=ImageReader.newInstance(size.getWidth(),size.getHeight(),ImageFormat.JPEG,2);
 reader.setOnImageAvailableListener(r->{try(Image im=r.acquireNextImage()){if(im==null)return;java.nio.ByteBuffer buf=im.getPlanes()[0].getBuffer();byte[] data=new byte[buf.remaining()];buf.get(data);File f=new File(getFilesDir(),"gem-"+System.currentTimeMillis()+".jpg");try(FileOutputStream out=new FileOutputStream(f)){out.write(data);}say("Saved "+f.getName());}catch(Exception e){say(e.toString());}},h);
 camera.createCaptureSession(Arrays.asList(preview,reader.getSurface()),new CameraCaptureSession.StateCallback(){
 public void onConfigured(CameraCaptureSession s){if(!active){s.close();return;}session=s;refresh();}
 public void onConfigureFailed(CameraCaptureSession s){say("Session configuration failed");}
 },h);
 }catch(Exception e){say(e.toString());}}
 void settings(CaptureRequest.Builder b){
 b.set(CaptureRequest.CONTROL_MODE,CaptureRequest.CONTROL_MODE_AUTO);
 b.set(CaptureRequest.CONTROL_AE_MODE,autoExposure?CaptureRequest.CONTROL_AE_MODE_ON:CaptureRequest.CONTROL_AE_MODE_OFF);
 b.set(CaptureRequest.CONTROL_AF_MODE,autofocus&&maxFocus>0?CaptureRequest.CONTROL_AF_MODE_CONTINUOUS_PICTURE:CaptureRequest.CONTROL_AF_MODE_OFF);
 if(!autofocus&&maxFocus>0)b.set(CaptureRequest.LENS_FOCUS_DISTANCE,Math.min(maxFocus,overrideFocus!=null?overrideFocus:focus.getProgress()/10f));
 if(!autoExposure){b.set(CaptureRequest.SENSOR_SENSITIVITY,Math.max(minIso,Math.min(maxIso,26+iso.getProgress())));
 b.set(CaptureRequest.SENSOR_EXPOSURE_TIME,Math.max(minTime,Math.min(maxTime,(long)times[exposure.getProgress()])));}
 b.set(CaptureRequest.FLASH_MODE,hasFlash&&torch.isChecked()?CaptureRequest.FLASH_MODE_TORCH:CaptureRequest.FLASH_MODE_OFF);
 }
 void refresh(){if(session==null)return;try{CaptureRequest.Builder b=camera.createCaptureRequest(CameraDevice.TEMPLATE_PREVIEW);b.addTarget(preview);settings(b);session.setRepeatingRequest(b.build(),new CameraCaptureSession.CaptureCallback(){public void onCaptureCompleted(CameraCaptureSession ss,CaptureRequest req,TotalCaptureResult r){actualFocus=r.get(CaptureResult.LENS_FOCUS_DISTANCE);actualTime=r.get(CaptureResult.SENSOR_EXPOSURE_TIME);actualIso=r.get(CaptureResult.SENSOR_SENSITIVITY);if(!scanning) say("Vraag "+(overrideFocus!=null?overrideFocus:focus.getProgress()/10f)+" D | Lens "+actualFocus+" D | ISO "+actualIso+" | ns "+actualTime+" | AF "+r.get(CaptureResult.CONTROL_AF_STATE)+" | Lensstaat "+r.get(CaptureResult.LENS_STATE)+(android.os.Build.VERSION.SDK_INT>=29?" | Fysiek "+r.get(CaptureResult.LOGICAL_MULTI_CAMERA_ACTIVE_PHYSICAL_ID):""));}},h);say("Focus "+focus.getProgress()/10f+" D | ISO "+(26+iso.getProgress())+" | "+times[exposure.getProgress()]/1000000f+" ms");}catch(Exception e){say(e.toString());}}
 void capture(){if(session==null||scanning)return;try{CaptureRequest.Builder b=camera.createCaptureRequest(CameraDevice.TEMPLATE_STILL_CAPTURE);b.addTarget(reader.getSurface());settings(b);session.capture(b.build(),null,h);}catch(Exception e){say(e.toString());}}
 void startScan(){if(session==null||scanning||maxFocus<=0)return;if(autofocus){say("Schakel Samsung autofocus eerst uit");return;}scanning=true;step=0;best=-1;bestFocus=focus.getProgress();scan(++generation);}
 void scan(int token){if(!scanning||token!=generation||session==null)return;
 if(step>20){scanning=false;focus.setProgress(bestFocus);refresh();return;}
 focus.setProgress(step*5);refresh();say("Focusmeting "+step+"/20");
 h.postDelayed(()->{if(!scanning||token!=generation)return;
 Bitmap b=view.getBitmap(320,240);if(b==null){scanning=false;return;}
 double score=0;int n=0;
 for(int y=62;y<178;y+=2)for(int x=82;x<238;x+=2){
 int p=b.getPixel(x,y),q=b.getPixel(x+2,y),r=b.getPixel(x,y+2);
 int a=Color.red(p)+Color.green(p)+Color.blue(p),c=Color.red(q)+Color.green(q)+Color.blue(q),d=Color.red(r)+Color.green(r)+Color.blue(r);
 if(a>30&&a<735&&c<735&&d<735){score+=(a-c)*(a-c)+(a-d)*(a-d);n++;}}
 b.recycle();score=n>100?score/n:-1;
 if(score>best){best=score;bestFocus=step*5;}
 step++;scan(token);
 },900);}
 void scaleTest(float[] values,int i,int token){
 if(!active||session==null||token!=generation||!scanning)return;
 if(i==values.length){scanning=false;overrideFocus=null;afRestore();return;}
 overrideFocus=values[i];refresh();say("Test "+(i+1)+"/"+values.length+" vraag "+overrideFocus);
 h.postDelayed(()->{if(token!=generation||!scanning)return;
 String line="request="+values[i]+" reported="+actualFocus+" ISO="+actualIso+" exposure="+actualTime;
 try(FileWriter w=new FileWriter(new File(getFilesDir(),"focus-scale.txt"),true)){w.write(line+"\n");}catch(Exception e){say(e.toString());}
 say(line);h.postDelayed(()->scaleTest(values,i+1,token),900);
 },1500);
 }
 void afRestore(){say("Focusproef klaar; schakel autofocus weer in");refresh();}
}
