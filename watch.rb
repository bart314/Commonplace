
require 'listen'

PROJECT_DIR = File.expand_path(__dir__)
SOURCE_DIR  = File.join(PROJECT_DIR, 'src')

def build_site
  puts "\nBuilding site..."

  if system('python3', 'build.py', chdir: PROJECT_DIR)
    puts "Build successful. Reloading Safari..."

    applescript = <<~APPLESCRIPT
      tell application "Safari"
          if (count of windows) > 0 then
              tell current tab of front window
                  do JavaScript "window.location.reload();"
              end tell
          end if
      end tell
    APPLESCRIPT

    system('osascript', '-e', applescript)
  else
    puts "Build failed. Safari not reloaded."
  end
end

puts "Watching #{SOURCE_DIR} for changes..."

listener = Listen.to(SOURCE_DIR, latency: 0.5) do |modified, added, removed|
  changed = modified + added + removed

  unless changed.empty?
    puts "\nChanged files:"
    changed.each { |file| puts "  #{file}" }
    build_site
  end
end

listener.start

puts "Watching... Press Ctrl-C to stop."

sleep
