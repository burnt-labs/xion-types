require_relative "xion_types/version"

# Generated files require their dependencies by proto package path
# (e.g. 'cosmos_proto/cosmos_pb', 'gogoproto/gogo_pb'), which resolve under
# lib/xion_types, so that directory has to be on the load path.
$LOAD_PATH.unshift(File.join(__dir__, "xion_types")) unless $LOAD_PATH.include?(File.join(__dir__, "xion_types"))

Dir[File.join(__dir__, "xion_types", "**", "*.rb")].sort.each do |file|
  require file
end

module XionTypes
end
